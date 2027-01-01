# AI review: KonfAI

> **AI-generated review, not yet checked by a maintainer.** Several AI models (listed below) read this extension's source as text; nothing was run. Findings can be wrong. Quotes were checked automatically against the source; anything marked *unverified* may be invented. A Slicer maintainer's verdict, when there is one, is shown on the dashboard.

- Source: https://github.com/vboussot/SlicerKonfAI at commit `67776b1a948593e52745d21ae718b86bc20cce13`
- Context: Extensions Index catalog entry
- Panel: standard (Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`), Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`), DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`), Claude Haiku 5.5, code only (`anthropic/claude-haiku-5.5`))
- Reviewed 2027-01-01T12:13:50Z; cost $0.13

## Overall

| Criterion | deepseek | flash-lite | haiku |
|---|---|---|---|
| safety | minor | ok | blocking |
| environment | concern | ok | concern |
| packaging | concern | ok | minor |
| license | ok | ok | ok |
| soundness | concern | ok | minor |
| utility | ok | ok | minor |
| **overall** | needs fixes | no concerns | needs fixes |

## What each reviewer says the extension does

- **deepseek**: SlicerKonfAI is a 3D Slicer module (category Pipelines) that runs "KonfAI Apps" — packaged deep-learning workflows for segmentation, synthetic CT and registration — on volumes in the scene, downloading apps/weights from Hugging Face or local folders, with reference-based evaluation, uncertainty estimation, and local or remote GPU execution. It also exposes a Python facade (KonfAILib) that sister extensions (ImpactSynth, ImpactReg) build on.
- **flash-lite**: KonfAI is a 3D Slicer extension that runs declarative deep learning apps (segmentation, synthetic CT, and registration) from Hugging Face or local folders on scene volumes, supporting evaluation, uncertainty estimation, and local or remote GPU execution.
- **haiku**: SlicerKonfAI is a Slicer module that runs KonfAI Apps (segmentation, synthetic CT, registration) from Hugging Face or local folders on the scene's volumes, with evaluation, uncertainty estimation, and local or remote GPU execution. It is aimed at medical-imaging researchers who want to run pretrained KonfAI pipelines inside Slicer.

## Automatic checks (no AI; no vote removes these)

- **check**: Runs code built at run time (exec/eval), [`KonfAI/KonfAILib/widgets/app_template.py:200`](https://github.com/vboussot/SlicerKonfAI/blob/67776b1a948593e52745d21ae718b86bc20cce13/KonfAI/KonfAILib/widgets/app_template.py#L200): `return RemoteServer(name, host, port) if host != "None" else None, eval(ok)`
- **check**: Installs many packages (13 packages), [`KonfAI/KonfAILib/logic/dependencies.py:133`](https://github.com/vboussot/SlicerKonfAI/blob/67776b1a948593e52745d21ae718b86bc20cce13/KonfAI/KonfAILib/logic/dependencies.py#L133): `h5py, huggingface-hub, keyring, konfai-apps, konfai-studio, lxml, numpy, nvidia-ml-py, psutil, requests, ruamel-yaml, tensorboard, tqdm`

## Disagreements (start here)

### D1. eval() on a scene-stored parameter string enables code execution when a shared scene is opened
severity dispute; category safety; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **real, blocking (3 of 3)**
- **deepseek** (minor, high confidence, quote verified) [`KonfAI/KonfAILib/widgets/app_template.py:199`](https://github.com/vboussot/SlicerKonfAI/blob/67776b1a948593e52745d21ae718b86bc20cce13/KonfAI/KonfAILib/widgets/app_template.py#L199): The flagged eval() only evaluates the 'ok' field of the module's own parameter node, which the code writes as 'True'/'False' (core_widget.py:349, 378; app_template.py:242). It is not reachable from files users share or from network data, so it is not a code-execution path — but it is unnecessary and would become dangerous if the parameter format ever changed.
  ```
              name, host, port, ok = self._parameter_node.GetParameter("RemoteServer").split("|")
              return RemoteServer(name, host, port) if host != "None" else None, eval(ok)
  ```
  Suggestion: Replace with `ok == "True"`.
- **flash-lite** (minor, high confidence, quote verified) [`KonfAI/KonfAILib/widgets/app_template.py:200`](https://github.com/vboussot/SlicerKonfAI/blob/67776b1a948593e52745d21ae718b86bc20cce13/KonfAI/KonfAILib/widgets/app_template.py#L200): Using `eval()` on data retrieved from settings/parameter nodes is poor practice, although in this specific case `ok` is stored as a boolean string ("True"/"False") by the extension itself. It poses a minor robustness/code-quality issue rather than a remote code execution vulnerability, but should be cleaned up.
  ```
  return RemoteServer(name, host, port) if host != "None" else None, eval(ok)
  ```
  Suggestion: Replace `eval(ok)` with `str(ok).lower() == 'true'` or `bool(int(ok))` since `ok` is a boolean string retrieved from settings/parameter nodes.
- **haiku** (blocking, medium confidence, quote verified) [`KonfAI/KonfAILib/widgets/app_template.py:198`](https://github.com/vboussot/SlicerKonfAI/blob/67776b1a948593e52745d21ae718b86bc20cce13/KonfAI/KonfAILib/widgets/app_template.py#L198): GetParameter("RemoteServer") reads a string from the module's parameter node. That node is part of the MRML scene, so it is saved in .mrb files and can be supplied by anyone who shares a scene. split("|") accepts any fourth field, and eval(ok) executes it. get_remote_server() runs from AppTemplateWidget.on_run_button and from KonfAIAppSelectionPanel.on_app_selected (selection.py line 267, reached from the enter() path). A user who opens a crafted scene and then opens the KonfAI module would run attacker-chosen Python in Slicer. The code only needs to compare against the strings "True"/"False".
  ```
  if self._parameter_node is not None and self._parameter_node.GetParameter("RemoteServer") != "None|True":
      name, host, port, ok = self._parameter_node.GetParameter("RemoteServer").split("|")
      return RemoteServer(name, host, port) if host != "None" else None, eval(ok)
  ```
  Suggestion: Replace eval(ok) with an explicit parse, e.g. ok == "True", and validate that name/host/port are well formed. Do not eval any value read from the scene.
- haiku on re-check: **rating blocking**: KonfAI/KonfAILib/widgets/app_template.py:197-200 reads GetParameter("RemoteServer") from the module's vtkMRMLScriptedModuleNode, splits it into four fields, and calls eval(ok) on the last one with no allow-list. Scene parameters are serialized into .mrb/.mrml files, so a crafted shared scene can set an arbitrary fourth field. The rubric names eval on data in user-shared files as blocking. Reachability: get_remote_server() is called from on_run_button (app_template.py:232) and from KonfAILib/widgets/panels/selection.py:267 in on_app_selected. Opening a crafted scene and then using the module can therefore reach eval, so deepseek's premise that the value cannot come from shared files is wrong. The payload needs no '|' to pass the split. Haiku's line references are accurate. Flash-lite's and deepseek's 'minor' ratings underrate this. The rating for safety should be blocking.
- flash-lite on re-check: **rating minor**: KonfAI/KonfAILib/widgets/app_template.py lines 197-200 uses eval(ok) on parameter node data.
- deepseek on re-check: **real: yes, blocking**: KonfAI/KonfAILib/widgets/app_template.py:197-202: `if self._parameter_node is not None and self._parameter_node.GetParameter("RemoteServer") != "None|True":` then `name, host, port, ok = self._parameter_node.GetParameter("RemoteServer").split("|")` and `return RemoteServer(name, host, port) if host != "None" else None, eval(ok)`. The parameter node is the ScriptedLoadableModuleLogic parameter node (core_widget.py:477 `self._parameter_node = self.getParameterNode()`), a vtkMRMLScriptedModuleNode whose string parameters are serialized into the .mrml/.mrb scene, so the fourth field is attacker-controlled whenever a user opens a scene made by someone else. The guard only excludes the exact string "None|True"; any `a|b|1|<python>` value reaches eval. get_remote_server() is called from AppTemplateWidget.on_run_button (app_template.py:232 `remote_server, ok = self.get_remote_server()`) and from KonfAIAppSelectionPanel.on_app_selected (panels/selection.py:267 `remote_server, _ = self.get_remote_server()`), both reachable in ordinary GUI use after the module is opened. The rubric explicitly treats eval of data from files users share as blocking; the code only needs `ok == "True"` comparison

### D2. Bearer token sent over plain HTTP by default and passed on the command line
single; category safety; raised by haiku; outcome after cross-examination: **real, minor (3 of 3)**
- **haiku** (major, medium confidence, quote verified) [`KonfAI/KonfAILib/logic/servers.py:55`](https://github.com/vboussot/SlicerKonfAI/blob/67776b1a948593e52745d21ae718b86bc20cce13/KonfAI/KonfAILib/logic/servers.py#L55): HTTPS defaults to False, so the Authorization: Bearer token and the image data travel unencrypted unless the user ticks HTTPS. cli_args() also passes the token as an argv entry (`--token`), where other local users can see it in the process list. Both are user-configured, so this is a weakness rather than a backdoor.
  ```
  stored = stored_servers().get(name, {}) if https is None else {}
  self.https = bool(stored.get("https", False)) if https is None else https
  ```
  Suggestion: Default to HTTPS for non-loopback hosts and warn when a token is used over HTTP. Pass the token through an environment variable or a file with restricted permissions.
- haiku on re-check: **rating minor**: KonfAILib/logic/servers.py:55-57: when the stored entry lacks 'https', the default is False (`bool(stored.get("https", False))`). get_url() at line 76 then uses http, so the Bearer token (get_headers, line 72) and images go in plaintext. cli_args() at lines 85-86 puts the token on argv as `--token`, where other local users can see it in the process list. The user picks the host and transport, so this is a weakness with user-configured behavior, not a hidden path. I rate it minor, below haiku's major, because the user explicitly configures the server and the transport.
- flash-lite on re-check: **rating minor**: KonfAI/KonfAILib/logic/servers.py lines 55-57, 85-86 uses HTTP by default and passes token in CLI argv.
- deepseek on re-check: **real: yes, minor**: KonfAI/KonfAILib/logic/servers.py:55-57 `stored = stored_servers().get(name, {}) if https is None else {}` / `self.https = bool(stored.get("https", False)) if https is None else https`, and servers.py:76 `return f"{'https' if self.https else 'http'}://{self.host}:{self.port}"`, so a server rebuilt from name/host/port defaults to plain HTTP while servers.py:70-72 attaches `{"Authorization": f"Bearer {self.token}"}` and servers.py:84-86 puts the token in argv (`args += ["--token", self.token]`). Real, but both the server and its transport are chosen by the user (Localhost is the default entry, core_widget.py:708), so this is a hardening/credential-exposure weakness rather than a concrete harm path in default use; I would rate it minor and fix it by defaulting to HTTPS and passing the token via env/stdin.

### D3. Module enter() pip-installs konfai-apps and a list of packages including numpy into Slicer's Python
single; category environment; raised by deepseek; outcome after cross-examination: **real, major (3 of 3)**
- **deepseek** (major, high confidence, quote partly verified) [`KonfAI/KonfAILib/logic/dependencies.py:133`](https://github.com/vboussot/SlicerKonfAI/blob/67776b1a948593e52745d21ae718b86bc20cce13/KonfAI/KonfAILib/logic/dependencies.py#L133): core_widget.py:697-701 calls install_konfai() every time the module is entered, and install_package pins `konfai-apps==<latest PyPI version>` (line 112/128). The repair path additionally force-reinstalls konfai-apps with --no-deps and then installs unpinned `numpy`, `requests`, `tqdm`, etc., which can upgrade or downgrade packages Slicer bundles and break other extensions or Slicer itself. The user is asked for consent, but the consent text does not say that Slicer's own numpy/requests may be replaced.
  ```
      if not install_package("konfai-apps", "KonfAI"):
          return False
  ...
              slicer.util.pip_install(f"--upgrade --force-reinstall --no-deps konfai-apps=={latest}")
              slicer.util.pip_install(
                  "tqdm numpy ruamel.yaml psutil tensorboard lxml h5py nvidia-ml-py requests huggingface_hub"
  ```
  Suggestion: Install only `konfai-apps` (let its own metadata resolve dependencies), avoid the unpinned numpy/requests reinstall, and state in the consent dialog which Slicer-bundled packages may be affected. Consider checking for an existing compatible install before offering an upgrade on every enter().
- haiku on re-check: **rating concern**: KonfAILib/widgets/core_widget.py:697-701: enter() calls install_torch() and install_konfai() every time. KonfAILib/logic/dependencies.py:133 calls install_package("konfai-apps"), and lines 112 and 128 run pip_install(f"{package}=={latest}") into Slicer's Python. That install can pull in runtime requirements that upgrade Slicer-bundled packages such as numpy or requests, and konfai-apps is not installed with --no-deps on that path. The install is gated by ask_user_to_install_dependency, so consent exists, but the consent text does not warn that shared packages may be replaced. Severity is major and the environment rating is concern. Deepseek's claim that the consent text omits this is accurate, though it is a disclosure gap, not a silent install.
- flash-lite on re-check: **rating minor**: KonfAI/KonfAILib/logic/dependencies.py lines 132-156 installs packages via pip with user prompt.
- deepseek on re-check: **real: yes, major**: KonfAI/KonfAILib/widgets/core_widget.py:697-701 `def enter(self) -> None:` / `if not install_torch(): return` / `if not install_konfai(): return`, so every module entry runs the installer; KonfAILib/logic/dependencies.py:112 and :128 `slicer.util.pip_install(f"{package}=={latest}")` pin konfai-apps to whatever PyPI currently serves, and the repair path dependencies.py:153-156 runs `slicer.util.pip_install(f"--upgrade --force-reinstall --no-deps konfai-apps=={latest}")` followed by `slicer.util.pip_install("tqdm numpy ruamel.yaml psutil tensorboard lxml h5py nvidia-ml-py requests huggingface_hub")`. Consent is requested (dependencies.py:104-110, 144-149) but the text never mentions that Slicer's own numpy/requests may be replaced. Note also servers.py:58-62 silently `slicer.util.pip_install("keyring")` with no consent at RemoteServer construction. Real environment change to Slicer's shared Python; major. (install_torch only checks `import torch` and correctly refuses to pip-install torch — good.)

### D4. Unpinned pip install of shared dependencies during konfai-apps repair
single; category environment; raised by haiku; outcome after cross-examination: **real, major (3 of 3)**
- **haiku** (major, medium confidence, quote verified, other lines) [`KonfAI/KonfAILib/logic/dependencies.py:100`](https://github.com/vboussot/SlicerKonfAI/blob/67776b1a948593e52745d21ae718b86bc20cce13/KonfAI/KonfAILib/logic/dependencies.py#L100): This runs after the user confirms a repair. It installs unpinned versions of packages that Slicer bundles (numpy, requests) and other shared libraries into Slicer's own Python. That can change or downgrade what other extensions and Slicer itself rely on. The same applies to install_package, which pins only the konfai-apps version and not its runtime dependencies.
  ```
  slicer.util.pip_install(
      "tqdm numpy ruamel.yaml psutil tensorboard lxml h5py nvidia-ml-py requests huggingface_hub"
  )
  ```
  Suggestion: Install only what is missing and never upgrade Slicer-bundled packages. Or use the SlicerPyTorch/NNUNet-style approach and constrain dependencies with the versions Slicer ships.
- haiku on re-check: **rating concern**: KonfAILib/logic/dependencies.py:153-156 runs `pip_install("--upgrade --force-reinstall --no-deps konfai-apps==...")` and then `pip_install("tqdm numpy ruamel.yaml psutil tensorboard lxml h5py nvidia-ml-py requests huggingface_hub")`, with no pins. This code is real and only runs after the user accepts the repair prompt (lines 144-151). Pip normally leaves already-satisfied requirements alone, so the unpinned list mostly installs missing packages and does not downgrade bundled ones. The real environment risk is the konfai-apps install with dependencies in D3. Because the unpinned list can still shift shared packages, I rate it minor and treat it as part of the D3 concern.
- flash-lite on re-check: **rating minor**: KonfAI/KonfAILib/logic/dependencies.py lines 154-156 pip-installs unpinned shared packages on repair.
- deepseek on re-check: **real: yes, major**: Same code as D3, KonfAI/KonfAILib/logic/dependencies.py:154-156: `slicer.util.pip_install(
    "tqdm numpy ruamel.yaml psutil tensorboard lxml h5py nvidia-ml-py requests huggingface_hub"
)`. Unpinned, and the surrounding lines 152-153 do `--force-reinstall --no-deps konfai-apps=={latest}` so nothing constrains what pip does to numpy/requests/h5py that Slicer bundles. Runs inside Slicer's own interpreter and can upgrade or downgrade packages other extensions rely on. Real, major; harmless-mistake style dependency handling rather than anything concealed.

### D5. register_apps references a non-existent self.KonfAICoreWidget attribute
single; category soundness; raised by deepseek; outcome after cross-examination: **real, major (2 of 3)**
- **deepseek** (major, high confidence, quote verified) [`KonfAI/KonfAILib/widgets/core_widget.py:445`](https://github.com/vboussot/SlicerKonfAI/blob/67776b1a948593e52745d21ae718b86bc20cce13/KonfAI/KonfAILib/widgets/core_widget.py#L445): KonfAICoreWidget has no attribute `KonfAICoreWidget` (the .ui widget is only reachable through `self.ui`/`self.layout()`), so register_apps raises AttributeError. KonfAI.py:162 calls register_apps([prediction_widget]) during setup, so the app panel is never inserted and the module's main UI fails to build; the same call is the documented entry point for sister extensions (README lines 172-181).
  ```
              self.KonfAICoreWidget.layout().insertWidget(1, tab_widget)
          else:
              # Single app case: directly insert widget into layout
              app = apps[0]
              self.KonfAICoreWidget.layout().insertWidget(1, app)
  ```
  Suggestion: Use `self.layout().insertWidget(1, ...)` (or the stored ui_widget) instead of `self.KonfAICoreWidget.layout()`.
- haiku on re-check: **rating unknown**: KonfAILib/widgets/core_widget.py:445 and 449 use `self.KonfAICoreWidget.layout()`. No assignment of self.KonfAICoreWidget and no __getattr__ exists in the repo (search returned none). The .ui root is named KonfAICoreWidget (Resources/UI/KonfAICore.ui:4), and it is added as a child of self at core_widget.py:96. Slicer's PythonQt may resolve child widgets by objectName as attributes, in which case this works. KonfAI.py:162 calls register_apps during setup, and the Testing/Python/KonfAIApiContractTest.py tests call it, so a hard AttributeError on every module load is unlikely. I could not run it, so the reviewer's claim is unconfirmed and probably overstated. If the lookup fails, it is a major soundness bug that breaks the whole UI.
- flash-lite on re-check: **rating minor**: KonfAI/KonfAILib/widgets/core_widget.py lines 445-449 references self.KonfAICoreWidget.
- deepseek on re-check: **real: yes, major**: KonfAI/KonfAILib/widgets/core_widget.py:445 `self.KonfAICoreWidget.layout().insertWidget(1, tab_widget)` and :449 `self.KonfAICoreWidget.layout().insertWidget(1, app)`. In class KonfAICoreWidget (defined core_widget.py:61) the .ui child widgets are only exposed as `self.ui = slicer.util.childWidgetVariables(ui_widget)` (core_widget.py:97) and the widget's own layout via `self.layout()`; a repository-wide search for `KonfAICoreWidget` returns only the class definition and these two lines, and there is no `__getattr__` fallback. So register_apps raises AttributeError. KonfAI/KonfAI.py:162 `self.konfai_core.register_apps([prediction_widget])` runs inside setup(), so the app panel is never inserted and the module GUI fails to build; the same method is the documented integration point for sister extensions (README.md:178). Real; major (module unusable) but an ordinary bug, not a safety issue.

### D6. Rating of safety
rating dispute; category safety; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by majority: blocking (2 of 3)**
Ratings: deepseek minor, flash-lite ok, haiku blocking
- haiku on re-check: **rating blocking**: Safety rating should follow D1, which is a confirmed eval of scene-stored data reachable from a shared .mrb with a concrete path (app_template.py:197-200, called from app_template.py:232 and selection.py:267). Deepseek's minor and flash-lite's ok ratings do not account for this. D2 adds a minor weakness. Haiku's blocking is supported.
- flash-lite on re-check: **rating minor**: Safety issues are minor/local robustness concerns rather than severe remote exploits.
- deepseek on re-check: **rating blocking**: Safety follows D1: eval() of a scene-restored parameter string (KonfAI/KonfAILib/widgets/app_template.py:198-200) gives a concrete code-execution path when a user opens a scene authored by someone else and then runs an app, and the rubric names eval of data from files users share as blocking. Secondary, non-blocking: plaintext-HTTP default with bearer token in argv (servers.py:55-57, 84-86). flash-lite's 'ok' rating is not supportable given the eval sink; deepseek's 'minor' understates reachability because the value lives in the saved scene.

### D7. Rating of environment
rating dispute; category environment; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled: concern (concern, minor, concern)**
Ratings: deepseek concern, flash-lite ok, haiku concern
- haiku on re-check: **rating concern**: Supported by D3 (core_widget.py:697-701; dependencies.py:112, 128, 133, 153-156). The entry-time pip installs go into Slicer's shared Python, with pins only on konfai-apps and no check of shared requirements. This supports concern, not blocking, because the user is asked before an install when the package is missing or outdated. Flash-lite's ok does not account for the upgrade path.
- flash-lite on re-check: **rating minor**: Package installation uses pip with potential bundle conflicts on repair path, warranting minor concern.
- deepseek on re-check: **rating concern**: Environment follows D3/D4 (major): install_konfai()/install_package() run on every enter (core_widget.py:697-701), konfai-apps pinned to the latest PyPI release (dependencies.py:112, 128), and a repair path that force-reinstalls with --no-deps then pip-installs unpinned numpy/requests/h5py into Slicer's Python (dependencies.py:153-156); servers.py:61 additionally pip-installs keyring without asking. Consent is asked for the konfai-apps install but not for replacing Slicer-bundled packages, so this affects shared environment stability. PyTorch itself is correctly not pip-installed (dependencies.py:49-70).

### D8. Rating of packaging
rating dispute; category packaging; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled: ok (ok)**
Ratings: deepseek concern, flash-lite ok, haiku minor
- haiku on re-check: **rating unknown**: I did not inspect CMakeLists.txt, EXTENSION_DEPENDS, the catalog entry, or the file list beyond the CMakeLists.txt:29 reference to panels/selection.py. I cannot support either deepseek's concern or haiku's minor rating. Rate unknown until the packaging files are checked.
- flash-lite on re-check: **rating ok**: Packaging metadata and files appear properly organized.
- deepseek on re-check: **rating unknown**: I did not inspect KonfAI/CMakeLists.txt, the top-level CMakeLists.txt, or the extension catalog entry, so I cannot say whether every KonfAILib submodule (logic/, widgets/, widgets/panels/, widgets/dialogs/, Resources/UI, Resources/Icons) is installed and whether EXTENSION_DEPENDS/build_dependencies match. The file listing shows the expected layout exists, but that is not evidence of correct install rules. Rating unknown rather than adopting another reviewer's rating; see not_checked.

### D9. Rating of soundness
rating dispute; category soundness; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled: minor (minor, minor, concern)**
Ratings: deepseek concern, flash-lite ok, haiku minor
- haiku on re-check: **rating minor**: Deepseek's concern rests on D5, which I could not confirm as a defect. The eval issue in D1 is a safety issue, not a soundness one, and is already rated blocking under safety. I found no other confirmed soundness defect in the reviewed lines, so minor is the most my checks support. The soundness rating should be rechecked if D5 is confirmed as a real AttributeError.
- flash-lite on re-check: **rating minor**: Attribute error in register_apps affects soundness.
- deepseek on re-check: **rating concern**: Soundness follows D5 (major, verified AttributeError at core_widget.py:445/449 from KonfAI.py:162) plus other robustness problems I read: app_template.py:267-272 `except Exception as e:` / `print(e)` / `self.set_running(False)` swallows run failures instead of reporting them to the user, and core_widget.py:722-733 resets the remote-server selection from the scene parameter with `findText(remote_server.split("|")[0])` and no fallback check other than index == -1. Ordinary correctness issues, not safety.


## Findings from some reviewers

### App folder deletion uses a path derived from the app object
minor; safety; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`KonfAI/KonfAILib/widgets/panels/selection.py:375`](https://github.com/vboussot/SlicerKonfAI/blob/67776b1a948593e52745d21ae718b86bc20cce13/KonfAI/KonfAILib/widgets/panels/selection.py#L375): The 'Also delete the folder from disk' option removes `app.get_name()` relative to the process working directory rather than the absolute folder the user picked when adding the app. If the name is relative (or the CWD differs), the wrong directory could be removed; the user is warned, but the target is not shown before deletion.
  ```
          if chk.isChecked():
              if isinstance(app, LocalAppRepositoryFromDirectory):
                  try:
                      shutil.rmtree(app.get_name())
  ```
  Suggestion: Delete the absolute app directory (e.g. `app._app_directory / app._app_name`), show that path in the confirmation dialog, and refuse paths outside the user's chosen parent.

### Detached Studio server on loopback outlives Slicer; auto-installs konfai-studio
minor; safety; raised by haiku
- **haiku** (minor, medium confidence, quote verified) [`KonfAI/KonfAILib/widgets/core_widget.py:301`](https://github.com/vboussot/SlicerKonfAI/blob/67776b1a948593e52745d21ae718b86bc20cce13/KonfAI/KonfAILib/widgets/core_widget.py#L301): After the user confirms, the module starts konfai-studio, which listens on 127.0.0.1:8730 and keeps running after Slicer exits. The prompt discloses this, and the listener is bound to loopback. Its lifecycle and authentication were not checked. The Install path also runs pip_install('konfai-studio') after a prompt.
  ```
  subprocess.Popen(  # noqa: S603 - launching the user's own CLI, detached on purpose
      [executable],
      env=self._studio_env(executable),
  ```
  Suggestion: Confirm the Studio server's authentication and bind address, and document how to stop it.

### Icons used by the code are not installed by CMake
minor; packaging; raised by deepseek, haiku
- **deepseek** (minor, high confidence, quote verified) [`KonfAI/CMakeLists.txt:40`](https://github.com/vboussot/SlicerKonfAI/blob/67776b1a948593e52745d21ae718b86bc20cce13/KonfAI/CMakeLists.txt#L40): core_widget.py:136 loads `resource_path("Icons/studio.png")` and helpers.py:79 loads `resource_path(f"Icons/task_{name}.png")`, but neither studio.png nor the four task_*.png files are listed in MODULE_PYTHON_RESOURCES, so in an installed (non-source) build those icons resolve to non-existent paths and the Studio button / app task icons render blank.
  ```
    Resources/Icons/download.png
    Resources/Icons/folder.png
    Resources/Icons/gear.png
    Resources/Icons/${MODULE_NAME}.png
    Resources/Icons/refresh.png
  ```
  Suggestion: Add Resources/Icons/studio.png and Resources/Icons/task_app.png, task_segmentation.png, task_registration.png, task_synthesis.png to MODULE_PYTHON_RESOURCES.
- **haiku** (minor, medium confidence, quote verified) [`KonfAI/CMakeLists.txt:40`](https://github.com/vboussot/SlicerKonfAI/blob/67776b1a948593e52745d21ae718b86bc20cce13/KonfAI/CMakeLists.txt#L40): core_widget.py loads Icons/studio.png, and helpers.py loads Icons/task_<name>.png. Neither file is in this list, so a CMake install may omit them, and the UI would show blank icons. I could not confirm the file contents of Resources/Icons.
  ```
  Resources/Icons/download.png
  Resources/Icons/folder.png
  Resources/Icons/gear.png
  Resources/Icons/${MODULE_NAME}.png
  Resources/Icons/refresh.png
  ```
  Suggestion: Add studio.png and the task_*.png icons to MODULE_PYTHON_RESOURCES.

### Run failures are swallowed with print() instead of being shown to the user
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified, other lines) [`KonfAI/KonfAILib/widgets/app_template.py:108`](https://github.com/vboussot/SlicerKonfAI/blob/67776b1a948593e52745d21ae718b86bc20cce13/KonfAI/KonfAILib/widgets/app_template.py#L108): Any exception raised while preparing a run (e.g. missing input node, sitk write failure, konfai import error) is only printed to the Python console; the GUI log panel and the user see nothing and the progress bar stays at 0. Users cannot tell why Run did nothing.
  ```
              try:
                  function(remote_server, device)
              except Exception as e:
                  # Log the exception for debugging and reset running state
                  print(e)
                  self.set_running(False)
  ```
  Suggestion: Forward the exception to the log panel and/or slicer.util.errorDisplay with the traceback.

### keyring is installed silently at runtime in two places
minor; environment; raised by haiku
- **haiku** (minor, high confidence, quote verified) [`KonfAI/KonfAILib/logic/servers.py:58`](https://github.com/vboussot/SlicerKonfAI/blob/67776b1a948593e52745d21ae718b86bc20cce13/KonfAI/KonfAILib/logic/servers.py#L58): RemoteServer.__init__ installs keyring without asking the user. dialogs/remote_server.py lines 150-154 do the same. The install is not a large download and is not user-visible, but it still changes the shared environment without consent.
  ```
  try:
      import keyring
  except ImportError:
      slicer.util.pip_install("keyring")
  ```
  Suggestion: Ask the user before installing, or declare keyring as a dependency alongside konfai-apps.

### Catalog entry tracks the moving 'main' branch
info; packaging; raised by deepseek
- **deepseek** (info, high confidence, quote no quote) no file cited: The catalog entry uses scm_revision 'main' while this review covers commit 67776b1a948593e52745d21ae718b86bc20cce13; the approval therefore covers only the reviewed source, and later commits are unreviewed. Branch references are supported by policy, so this is informational.
  Suggestion: Optionally pin a tag or commit for reproducible builds.

### Model checkpoints from Hugging Face are deserialized by konfai-apps (not verified)
info; safety; raised by haiku
- **haiku** (info, low confidence, quote verified) [`KonfAI/KonfAI.py:155`](https://github.com/vboussot/SlicerKonfAI/blob/67776b1a948593e52745d21ae718b86bc20cce13/KonfAI/KonfAI.py#L155): The default apps come from a single author's Hugging Face repositories, and each app ships .pt weights and YAML configs that konfai-apps loads and runs. The weights are probably loaded with torch.load, which is pickle-based. I did not inspect konfai-apps, so I cannot say whether this is a concrete risk. The user must trust those repos.
  ```
  "VBoussot/ImpactSynth",
  "VBoussot/MRSegmentator-KonfAI",
  "VBoussot/TotalSegmentator-KonfAI",
  ```
  Suggestion: Document the trust model for app repositories, and pin revisions or verify checksums for defaults.

### No clinical-use disclaimer for AI outputs
info; utility; raised by deepseek
- **deepseek** (info, high confidence, quote verified) [`README.md:10`](https://github.com/vboussot/SlicerKonfAI/blob/67776b1a948593e52745d21ae718b86bc20cce13/README.md#L10): The module produces segmentations and synthetic CT from deep-learning models but neither the README nor the module help text states that results are for research use and must not be used for clinical decisions without validation.
  ```
  **SlicerKonfAI** runs **KonfAI Apps** inside 3D Slicer: published deep learning workflows for **segmentation**, **synthetic CT** and **registration**, packaged with their weights and their inference, evaluation and uncertainty configurations.
  ```
  Suggestion: Add a short research-use-only disclaimer to the README and the module help text.


## Reviewer summaries

### DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`): needs fixes
Well-structured, documented extension (Apache-2.0, tutorial, screenshots, API-contract tests). No concealed behavior, no telemetry, no data sent off-machine without the user's explicit action. Two environment problems stand out: `install_konfai()` runs at module `enter()` and pip-installs `konfai-apps` (pinned to latest PyPI) plus a list of packages including numpy, and the repair path force-reinstalls with `--no-deps` then unpinned `numpy`/`requests`/`tqdm` — this can downgrade/upgrade packages Slicer bundles. PyTorch itself is correctly delegated to SlicerPyTorch. The `eval(ok)` flagged by the scanner is a harmless (if sloppy) bool parse of an internal parameter, not a code-execution path. Packaging is mostly complete but `Icons/studio.png` and the `task_*.png` icons are used by the code yet not installed by CMake.
Not checked: The external `konfai-apps`, `konfai`, `konfai-studio` and `huggingface_hub` packages (PyPI) and the Hugging Face app repositories/weights were not available for inspection; their dependency metadata (whether they pull torch or pin Slicer-bundled packages) is unknown.; The three MP4 videos and the PNG/JPG screenshots were not readable (binary/large).; The .ui files were only partially inspected (widget names in KonfAICore.ui); the other five .ui files were not read in full.; The `konfai-studio` local web server on 127.0.0.1:8730 and the `claude` CLI it launches were not inspected; only the launcher code in core_widget.py was reviewed.; No build or runtime test was performed; the register_apps AttributeError and the missing icons are from static reading only.; The exact commit 67776b1a948593e52745d21ae718b86bc20cce13 could not be verified against the repository; the files reviewed are those provided.
Questions for the author: Why does install_konfai() run on every module enter() and pin konfai-apps to the latest PyPI version, and why does the repair path reinstall unpinned numpy/requests/tqdm into Slicer's Python?; Is `self.KonfAICoreWidget.layout()` in register_apps intentional, or should it be `self.layout()`? As written, KonfAI.py setup() would raise AttributeError.; Should studio.png and the task_*.png icons be added to MODULE_PYTHON_RESOURCES so they exist in an installed build?; What does the `claude` CLI launched by KonfAI Studio do with the user's data, and is that disclosed to the user before the Studio server starts?

### Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`): no concerns
KonfAI is a well-engineered 3D Slicer extension integrating deep learning workflows (segmentation, synthetic CT, registration) via Hugging Face or local repositories. The code adheres closely to Slicer conventions, handles dependencies cleanly with user consent, implements robust QProcess wrapping with progress parsing, and includes comprehensive testing and documentation. The Apache 2.0 license grants clear distribution rights. Minor issues such as the redundant use of `eval()` on boolean strings can be easily cleaned up, but raise no safety concerns. 🟢 Recommend merge.
Not checked: All optional UI panels (inference.py, selection.py, dialogs) were not fully line-by-line read, but core logic, dependencies, server management, and process execution were fully inspected.

### Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`): needs fixes
The repo is a clean Apache-2.0 scripted module with CMake that lists all the Python files I checked. The main blocker is `get_remote_server()` in app_template.py, which calls `eval()` on a value read from the scene's parameter node. A crafted or shared MRML scene could then run arbitrary Python when the module is opened. Secondary concerns: unpinned package installs that can change Slicer's shared Python environment, a bearer token sent over plain HTTP by default, and a Studio server that outlives Slicer. I could not read the konfai/konfai-apps runtime, which loads model checkpoints, so that part is unverified.
Not checked: konfai and konfai-apps source (the app runtime, model loading, and the app.json handling that runs the YAML pipelines). Their safety properties are unverified.; KonfAI/KonfAILib/widgets/panels/selection.py beyond the first ~400 lines, including the add/remove local app code and the HF download path.; KonfAI/KonfAILib/widgets/panels/inference.py beyond line 400, including the parameter-override dialog.; The contents of KonfAI/Testing/Python (KonfAIApiContractTest.py) and the Resources/UI files.; README.md and TUTORIAL.md content: clinical-use disclaimer, model provenance and licensing of the downloaded weights.; The screenshot videos, which were not readable.; Whether Resources/Icons/studio.png and task_*.png exist in the repo.; The source repository at the pinned commit. The catalog uses scm_revision "main", so I could not confirm the exact revision reviewed.; No build, install, or run was attempted.
Questions for the author: Why does get_remote_server() use eval(ok) rather than a comparison with "True"? Could the RemoteServer parameter be written into a scene by any path other than the module itself?; Does the repair path (dependencies.py line 154) need to upgrade numpy, requests and the other listed packages, or can it install only what is missing?; Should the default for HTTPS be on for remote servers, and should the token be passed without argv?; Are studio.png and the task_*.png icons included in the build?

