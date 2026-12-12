# AI review: PyTorch

> **AI-generated review, not yet checked by a maintainer.** Several AI models (listed below) read this extension's source as text; nothing was run. Findings can be wrong. Quotes were checked automatically against the source; anything marked *unverified* may be invented. A Slicer maintainer's verdict, when there is one, is shown on the dashboard.

- Source: https://github.com/fepegar/SlicerPyTorch.git at commit `2724a5e7d966d28520db5b9b935cac8ff6cc254c`
- Context: Extensions Index catalog entry
- Panel: triage (Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`), Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`), DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`))
- Reviewed 2026-12-04T11:32:47Z; cost $0.03

## Overall

| Criterion | deepseek | flash-lite | haiku |
|---|---|---|---|
| safety | concern | ok | concern |
| environment | concern | ok | concern |
| packaging | ok | ok | ok |
| license | ok | ok | ok |
| soundness | minor | ok | minor |
| utility | ok | ok | ok |
| **overall** | needs fixes | no concerns | incomplete |

## What each reviewer says the extension does

- **deepseek**: PyTorch (SlicerPyTorch) provides the hidden "PyTorch Utils" module and the `PyTorchUtils` Python API that installs, detects, and uninstalls PyTorch/TorchVision inside 3D Slicer, choosing a CUDA/CPU computation backend via light-the-torch. It is the sanctioned PyTorch installer that other Slicer extensions import programmatically.
- **flash-lite**: The PyTorch extension provides utilities and a module UI in 3D Slicer to detect, install, uninstall, and utilize PyTorch and TorchVision using light-the-torch for hardware-compatible backend selection.
- **haiku**: Provides a hidden "PyTorch Utils" Slicer module that installs PyTorch (via light-the-torch, which selects a build matching the local NVIDIA driver) into Slicer's Python environment, and offers helpers that other extensions use to obtain torch. It is intended for Slicer users and extension developers who need PyTorch.

## Disagreements (start here)

### D1. Installer downgrades numpy (a Slicer-bundled package) on Intel macOS
single; category environment; raised by deepseek; outcome after cross-examination: **not re-checked**
- **deepseek** (major, high confidence, quote verified, other lines) [`PyTorchUtils/PyTorchUtils.py:239`](https://github.com/fepegar/SlicerPyTorch/blob/2724a5e7d966d28520db5b9b935cac8ff6cc254c/PyTorchUtils/PyTorchUtils.py#L239): On Intel macOS (including Rosetta2), installing PyTorch also forces numpy below 2.0 in Slicer's shared site-packages. numpy is bundled with Slicer and used by Slicer core and many other extensions; silently downgrading it can break those extensions or Slicer itself for users who never asked for anything but PyTorch, and the change persists after the PyTorch module is closed. The comment shows the authors know this is a workaround rather than a requirement of the extension.
  ```
    if macOSIntel:
      # On Intel macOS (and Rosetta2), the PyTorch version available on PyPI requires numpy<2, and installing it with pip will fail if numpy 2 is already installed. This is not an issue on other platforms where newer PyTorch versions are available.
      args.append("numpy<2")
  ```
  Suggestion: Avoid pinning numpy in the shared environment: install torch into an isolated environment, or at minimum warn the user explicitly that numpy will be downgraded and require confirmation, and document the affected platforms in the README.

### D2. light-the-torch is pip-installed from an unpinned moving branch archive
partial; category safety; raised by deepseek, haiku; outcome after cross-examination: **not re-checked**
- **deepseek** (major, high confidence, quote verified) [`PyTorchUtils/PyTorchUtils.py:286`](https://github.com/fepegar/SlicerPyTorch/blob/2724a5e7d966d28520db5b9b935cac8ff6cc254c/PyTorchUtils/PyTorchUtils.py#L286): Whenever light_the_torch is not importable (first install, or any import error), the module downloads and installs a zip of the `main` branch of Slicer/light-the-torch and runs its setup/build code inside the user's Slicer Python. Because the URL tracks a branch and no hash or version is pinned, whatever is on that branch at the moment of installation is executed; a force-push, account compromise, or accidental breakage on that branch reaches every user who clicks Install (or whose extension calls PyTorchUtilsLogic().torch). The version is additionally faked via SETUPTOOLS_SCM_PRETEND_VERSION so the installed artifact is not identifiable from its version string.
  ```
      import os
      os.environ["SETUPTOOLS_SCM_PRETEND_VERSION_FOR_LIGHT_THE_TORCH"] = "0.8.0"
      slicer.util.pip_install(
        'https://github.com/Slicer/light-the-torch/archive/main.zip')
  ```
  Suggestion: Pin to an immutable reference (a release tag or commit SHA, ideally with a hash-checked wheel/sdist) or install a released light-the-torch from PyPI, and record the expected version instead of overriding it with SETUPTOOLS_SCM_PRETEND_VERSION.
- **haiku** (major, high confidence, quote verified) [`PyTorchUtils/PyTorchUtils.py:287`](https://github.com/fepegar/SlicerPyTorch/blob/2724a5e7d966d28520db5b9b935cac8ff6cc254c/PyTorchUtils/PyTorchUtils.py#L287): The module pip-installs light-the-torch from the tip of a GitHub branch ('main'). Whatever is at that branch at install time runs inside Slicer's Python environment, with no commit or hash pinning. A compromise or unreviewed change in that repository would be executed on users' machines the next time they install PyTorch. The catalog entry also tracks scm_revision 'main', so this module's own source is not pinned either.
  ```
  os.environ["SETUPTOOLS_SCM_PRETEND_VERSION_FOR_LIGHT_THE_TORCH"] = "0.8.0"
        slicer.util.pip_install(
          'https://github.com/Slicer/light-the-torch/archive/main.zip')
  ```
  Suggestion: Pin the light-the-torch install to a specific commit archive URL (or a released version with a published hash), and consider pinning scm_revision in the catalog entry to a reviewed commit.

### D3. Rating of safety
rating dispute; category safety; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by majority: concern (2 of 3)**
Ratings: deepseek concern, flash-lite ok, haiku concern

### D4. Rating of environment
rating dispute; category environment; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by majority: concern (2 of 3)**
Ratings: deepseek concern, flash-lite ok, haiku concern


## Findings from some reviewers

### Assignment to read-only QComboBox.currentText in onDetect
minor; soundness; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`PyTorchUtils/PyTorchUtils.py:58`](https://github.com/fepegar/SlicerPyTorch/blob/2724a5e7d966d28520db5b9b935cac8ff6cc254c/PyTorchUtils/PyTorchUtils.py#L58): currentText is a read-only Qt property; assigning to it is not a supported way to restore the selection and may raise AttributeError in PythonQt, which would surface as 'Failed to detect compatible computation backends.' after the list has already been repopulated. The intended effect (restoring the previous selection) is not achieved either way.
  ```
      currentBackend = self.ui.backendComboBox.currentText
      self.ui.backendComboBox.clear()
      self.ui.backendComboBox.addItem("automatic")
      for backend in backends:
        self.ui.backendComboBox.addItem(backend)
      self.ui.backendComboBox.currentText = currentBackend
  ```
  Suggestion: Use setCurrentText(currentBackend) or findText/setCurrentIndex, and guard against the previous value no longer being in the list.

### Bare except clauses trigger a network install on any import error
minor; soundness; raised by deepseek, haiku
- **deepseek** (minor, high confidence, quote verified, other lines) [`PyTorchUtils/PyTorchUtils.py:90`](https://github.com/fepegar/SlicerPyTorch/blob/2724a5e7d966d28520db5b9b935cac8ff6cc254c/PyTorchUtils/PyTorchUtils.py#L90): The same pattern appears at lines 301-305. A bare `except:` catches KeyboardInterrupt, SystemExit and any unrelated error inside light_the_torch (e.g. a broken dependency), and in every case silently downloads and installs light-the-torch from the network. A user who cancels with Ctrl-C or whose installation is broken gets a network install attempt instead of an error message.
  ```
      try:
        import light_the_torch._patch
      except:
        PyTorchUtilsLogic._installLightTheTorch()
        import light_the_torch._patch
  ```
  Suggestion: Catch ImportError/ModuleNotFoundError explicitly and let other exceptions surface to the caller's error display.
- **haiku** (minor, medium confidence, quote verified, other lines) [`PyTorchUtils/PyTorchUtils.py:90`](https://github.com/fepegar/SlicerPyTorch/blob/2724a5e7d966d28520db5b9b935cac8ff6cc254c/PyTorchUtils/PyTorchUtils.py#L90): The code depends on light_the_torch._patch, light_the_torch._cb, and slicer.util._executePythonModule, which are private. Upstream changes can silently break installation or backend detection, and the bare except around the import (line 220 and 303) hides the real error and may trigger reinstall loops.
  ```
  try:
          import light_the_torch._patch
        except:
          PyTorchUtilsLogic._installLightTheTorch()
  ```
  Suggestion: Catch ImportError specifically, log the original exception, and document the pinned light-the-torch version that these private names correspond to.

### Confirmation skipped for explicit backend selection
minor; soundness; raised by haiku
- **haiku** (minor, medium confidence, quote verified) [`PyTorchUtils/PyTorchUtils.py:75`](https://github.com/fepegar/SlicerPyTorch/blob/2724a5e7d966d28520db5b9b935cac8ff6cc254c/PyTorchUtils/PyTorchUtils.py#L75): Confirmation before a large download is requested only when the backend is 'automatic'. When the user chooses a specific backend (for example cu121), torch is downloaded and installed (often several GB) without any confirmation dialog.
  ```
  askConfirmation = automaticBackend
            torchVersionRequirement = self.ui.torchVersionLineEdit.text
  ```
  Suggestion: Ask for confirmation in both cases, or at least show the exact pip arguments and download size estimate before proceeding.

### Global environment variable set in the Slicer process and never restored
minor; environment; raised by deepseek, haiku
- **deepseek** (minor, high confidence, quote verified) [`PyTorchUtils/PyTorchUtils.py:287`](https://github.com/fepegar/SlicerPyTorch/blob/2724a5e7d966d28520db5b9b935cac8ff6cc254c/PyTorchUtils/PyTorchUtils.py#L287): The variable is written into the Slicer process environment and left there for the rest of the session, so any later setuptools-scm based build performed in the same process (by this or another extension) inherits a spoofed version. It also makes the installed light-the-torch version indistinguishable from a real 0.8.0 release.
  ```
      os.environ["SETUPTOOLS_SCM_PRETEND_VERSION_FOR_LIGHT_THE_TORCH"] = "0.8.0"
  ```
  Suggestion: Set the variable only for the duration of the pip call (save and restore the previous value in a try/finally), or pass the version through pip's supported mechanism.
- **haiku** (minor, medium confidence, quote verified) [`PyTorchUtils/PyTorchUtils.py:286`](https://github.com/fepegar/SlicerPyTorch/blob/2724a5e7d966d28520db5b9b935cac8ff6cc254c/PyTorchUtils/PyTorchUtils.py#L286): os.environ is modified process-wide to set SETUPTOOLS_SCM_PRETEND_VERSION_FOR_LIGHT_THE_TORCH. The variable persists for the Slicer session and affects any later setuptools-scm builds in that process. It is scoped to a generic-looking name only partially, and is not restored afterward.
  ```
  import os
        os.environ["SETUPTOOLS_SCM_PRETEND_VERSION_FOR_LIGHT_THE_TORCH"] = "0.8.0"
  ```
  Suggestion: Set the variable only for the duration of the pip call (save and restore, or pass env to a subprocess), or remove the need for it by pinning the archive to a tagged release.

### Network install of light-the-torch without confirmation from the detect button
minor; environment; raised by deepseek
- **deepseek** (minor, high confidence, quote verified, other lines) [`PyTorchUtils/PyTorchUtils.py:90`](https://github.com/fepegar/SlicerPyTorch/blob/2724a5e7d966d28520db5b9b935cac8ff6cc254c/PyTorchUtils/PyTorchUtils.py#L90): Clicking 'show all compatible' (onDetect) calls getCompatibleComputationBackends, which installs light-the-torch from the network with no confirmation dialog, unlike installTorch which asks when the backend is 'automatic'. A user who only wanted to see which backends are available silently modifies their Slicer Python environment.
  ```
      try:
        import light_the_torch._patch
      except:
        PyTorchUtilsLogic._installLightTheTorch()
        import light_the_torch._patch
  ```
  Suggestion: Ask for confirmation before installing light-the-torch from this path, or state in the button tooltip that it may install a helper package.

### Private Slicer API used to run the installer, on the GUI thread
minor; soundness; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`PyTorchUtils/PyTorchUtils.py:224`](https://github.com/fepegar/SlicerPyTorch/blob/2724a5e7d966d28520db5b9b935cac8ff6cc254c/PyTorchUtils/PyTorchUtils.py#L224): The underscore-prefixed helper is not a public Slicer API and may change between Slicer versions, which would break installation for users on a newer Slicer. The call also runs a multi-minute pip download/install synchronously from the widget handler (only a wait cursor is shown), so the UI is blocked for the duration of a large torch download.
  ```
      slicer.util._executePythonModule('light_the_torch', args)
  ```
  Suggestion: Use the public slicer.util.pip_install / a documented API, and report progress (or run the install in a way that keeps the UI responsive) for a download that can take many minutes.

### getPyTorchHubModel downloads and executes third-party hubconf.py code
minor; safety; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`PyTorchUtils/PyTorchUtils.py:321`](https://github.com/fepegar/SlicerPyTorch/blob/2724a5e7d966d28520db5b9b935cac8ff6cc254c/PyTorchUtils/PyTorchUtils.py#L321): torch.hub.load clones the given GitHub repository and executes its hubconf.py, i.e. arbitrary remote code, and then downloads pretrained weights. Any extension calling this helper runs unverified third-party code with the user's privileges and network access; the helper itself performs no provenance or integrity check and the docstring does not warn about this.
  ```
      repo = f'{repoOwner}/{repoName}'
      if addPretrainedKwarg:
        kwargs['pretrained'] = True
      model = self.torch.hub.load(repo, modelName, *args, **kwargs)
  ```
  Suggestion: Document in the docstring that this executes remote code and downloads weights, and consider requiring an explicit opt-in flag from the calling code.

### torchInstalled() can raise instead of returning False
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`PyTorchUtils/PyTorchUtils.py:160`](https://github.com/fepegar/SlicerPyTorch/blob/2724a5e7d966d28520db5b9b935cac8ff6cc254c/PyTorchUtils/PyTorchUtils.py#L160): Only PackageNotFoundError is handled. If importlib.metadata.files('torch') returns None (possible for some installation layouts) the list comprehension raises TypeError, and if no entry contains 'METADATA' the [0] index raises IndexError; both propagate out of a predicate that callers treat as a boolean (updateVersionInformation, onInstallTorch, importTorch), producing 'unknown (corrupted installation?)' or a failed install instead of a clean 'not installed'. The computed metadataPath is also unused.
  ```
      import importlib.metadata
      try:
        metadataPath = [p for p in importlib.metadata.files('torch') if 'METADATA' in str(p)][0]
      except importlib.metadata.PackageNotFoundError as e:
        return False
  ```
  Suggestion: Wrap the whole lookup in a broad try/except returning False, or use importlib.util.find_spec('torch') / importlib.metadata.version('torch') and drop the unused variable.

### Module described as hidden but registered under a visible category
info; utility; raised by deepseek
- **deepseek** (info, high confidence, quote verified) [`PyTorchUtils/PyTorchUtils.py:17`](https://github.com/fepegar/SlicerPyTorch/blob/2724a5e7d966d28520db5b9b935cac8ff6cc254c/PyTorchUtils/PyTorchUtils.py#L17): helpText calls it 'This hidden module', yet it is listed in the Utilities category, so users will see it in the module selector. This is only a documentation inconsistency; the module is usable and documented in the README.
  ```
      self.parent.categories = ['Utilities']
      self.parent.dependencies = []
      self.parent.contributors = [
        "Fernando Perez-Garcia (University College London and King's College London)",
        "Andras Lasso (PerkLab Queen's University)",
      ]
  ```
  Suggestion: Either drop 'hidden' from the help text or remove the category if the module is meant to be API-only.

### Unnecessary large binaries committed to the repository
info; packaging; raised by deepseek
- **deepseek** (info, high confidence, quote no quote) [`logo_gimp.xcf:1`](https://github.com/fepegar/SlicerPyTorch/blob/2724a5e7d966d28520db5b9b935cac8ff6cc254c/logo_gimp.xcf#L1): logo_gimp.xcf (372 KB GIMP source) and a duplicate of PyTorch.png as PyTorchUtils/Resources/Icons/PyTorchUtils.png are committed. They do not break the build, but the GIMP source is not needed for packaging and only inflates the extension download.
  Suggestion: Remove the .xcf source from the repository (keep it outside version control) and reference a single icon file.


## Reviewer summaries

### DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`): needs fixes
Small, focused extension whose only job is to install PyTorch into Slicer's Python environment; no telemetry, no servers, no data access, no obfuscation, and no reviewer-directed text. Packaging and licensing are in order (Slicer BSD-style LICENSE, CMake installs the single module script and its resources, EXTENSION_DEPENDS "NA" matches empty build_dependencies). Two environment/supply-chain items should be fixed: light-the-torch is pip-installed from the moving `main` branch of a GitHub archive with no pin, and on Intel macOS the installer appends `numpy<2`, downgrading a package Slicer bundles. Remaining issues are ordinary robustness bugs (bare excepts, fragile metadata lookup, private Slicer API).
Not checked: Could not verify over the network that commit 2724a5e7d966d28520db5b9b935cac8ff6cc254c exists or that the reviewed files correspond to it; the catalog entry selects the moving branch `main`, so the reviewed snapshot is the one supplied in this prompt.; Could not inspect the contents, license, or history of the downloaded payload https://github.com/Slicer/light-the-torch/archive/main.zip, nor the PyTorch/torchvision wheels it installs.; Could not run the module, its unittest, or the extension build; no CI/CDash results were available to me.; Could not verify which numpy version current Slicer releases bundle (the numpy<2 finding assumes Slicer ships numpy 2.x).; Could not verify catalog schema validation of the JSON entry (no network access to the schema).
Questions for the author: Can the light-the-torch dependency be pinned to a release tag or commit SHA (or installed from PyPI) instead of the moving `main` branch archive?; Is the `numpy<2` downgrade on Intel macOS still required, and could it be avoided or at least gated behind an explicit user warning?; Should the 'show all compatible' button ask before installing light-the-torch into the user's Slicer environment?

### Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`): no concerns
The PyTorch extension for 3D Slicer is well-structured, follows Slicer scripted module conventions, and safely handles PyTorch and TorchVision installation via light-the-torch upon user request. All inspected files and catalog entry metadata are correct and meet Slicer Extensions Index standards.
Not checked: External dependencies fetched via light-the-torch from PyPI at runtime.

### Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`): incomplete
The extension is a small, readable ScriptedLoadableModule with no telemetry, no network servers, and no unsafe deserialization. The main concerns are supply-chain and environment related: light-the-torch is installed from an unpinned, mutable GitHub branch archive, and the catalog entry tracks branch "main" rather than a commit. It also sets a global environment variable at install time. Those are major issues to fix, not blockers for a Slicer-maintained PyTorch extension. The LICENSE is a BSD-style Slicer license that permits distribution. I did not run anything or inspect the upstream repository beyond the provided files.</summary>
<parameter name="overall">needs fixes
Not checked: Upstream light-the-torch repository contents and whether main.zip at review time matches any reviewed revision (no network access).; The upstream SlicerPyTorch repository at commit 2724a5e7; only the index-provided files were inspected, and scm_revision 'main' was not resolved.; PyTorchUtils.ui contents beyond its existence in the listing and the Icons file contents.; CDash test results and CI build reports for the extension.; Whether the Windows torch version exclusion and macOS numpy pin behave as intended on each platform.

