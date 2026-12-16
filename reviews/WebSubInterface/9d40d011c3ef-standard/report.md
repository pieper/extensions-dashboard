# AI review: WebSubInterface

> **AI-generated review, not yet checked by a maintainer.** Several AI models (listed below) read this extension's source as text; nothing was run. Findings can be wrong. Quotes were checked automatically against the source; anything marked *unverified* may be invented. A Slicer maintainer's verdict, when there is one, is shown on the dashboard.

- Source: https://github.com/mbellehumeur/SlicerWebSub.git at commit `9d40d011c3ef80546227a747538b9b927dd455dd`
- Context: pull request 2466 to the Extensions Index
- Panel: standard (Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`), Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`), DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`), Claude Haiku 5.5, code only (`anthropic/claude-haiku-5.5`))
- Reviewed 2026-12-16T03:15:48Z; cost $0.08

## Overall

| Criterion | deepseek | flash-lite | haiku |
|---|---|---|---|
| safety | minor | ok | minor |
| environment | minor | ok | ok |
| packaging | ok | ok | ok |
| license | ok | ok | minor |
| soundness | minor | ok | minor |
| utility | ok | ok | ok |
| **overall** | minor issues | no concerns | minor issues |

## What each reviewer says the extension does

- **deepseek**: WebSubInterface implements a Slicer WebSub/FHIRcast-style hub (a FastAPI server that can be started from Slicer, plus a set of browser SPAs) and an "Image Display Client" section in Slicer that subscribes to hub topics so studies, scenes and conference events can be pushed between Slicer instances and browsers. It targets Slicer users who want collaborative/conference imaging workflows and hub-based worklist integration.
- **flash-lite**: WebSubInterface connects 3D Slicer to WebSub messaging hubs, provides an embedded local hub server, and integrates image display clients, worklists, conferencing tools, and AI orchestration.
- **haiku**: WebSubInterface is a 3D Slicer scripted module that runs a local FastAPI/WebSocket 'Slicer WebSub' hub as a child process and connects Slicer's Image Display client to hubs (local, or demo/OIDC cloud hubs) for worklist, conference and image-sharing workflows. It is intended for clinicians, educators and researchers who need DICOM/worklist interoperability inside Slicer.

## Automatic checks (no AI; no vote removes these)

- **check**: Reads an access token or API key from the environment, [`WebSubInterface/hub/idc_nl_anthropic.py:67`](https://github.com/mbellehumeur/SlicerWebSub/blob/9d40d011c3ef80546227a747538b9b927dd455dd/WebSubInterface/hub/idc_nl_anthropic.py#L67): `return bool(str(os.getenv("ANTHROPIC_API_KEY") or "").strip())`
- **check**: Reads an access token or API key from the environment, [`WebSubInterface/hub/idc_nl_anthropic.py:236`](https://github.com/mbellehumeur/SlicerWebSub/blob/9d40d011c3ef80546227a747538b9b927dd455dd/WebSubInterface/hub/idc_nl_anthropic.py#L236): `api_key = str(os.getenv("ANTHROPIC_API_KEY") or "").strip()`
- **check**: Reads an access token or API key from the environment, [`WebSubInterface/hub/segment_label_translate.py:109`](https://github.com/mbellehumeur/SlicerWebSub/blob/9d40d011c3ef80546227a747538b9b927dd455dd/WebSubInterface/hub/segment_label_translate.py#L109): `api_key = str(os.getenv("ANTHROPIC_API_KEY") or "").strip()`
- **note**: Code files no reviewer read (64 of 101 code files), [`WebSubInterface/Lib/ConferenceDialog.py`](https://github.com/mbellehumeur/SlicerWebSub/blob/9d40d011c3ef80546227a747538b9b927dd455dd/WebSubInterface/Lib/ConferenceDialog.py): `WebSubInterface/Lib/ConferenceDialog.py, WebSubInterface/Testing/Python/run_live_smokes.py, WebSubInterface/Testing/Python/test_install_spa_zip.py, WebSubInterf`

## Found only when comments and documentation were hidden

A reviewer that saw the code without comments, docstrings or documentation raised these; the others did not. Prose that contradicts the code is a warning sign.

- **haiku-code** (major, medium confidence, quote verified) [`WebSubInterface/Lib/hub_presets.py:49`](https://github.com/mbellehumeur/SlicerWebSub/blob/9d40d011c3ef80546227a747538b9b927dd455dd/WebSubInterface/Lib/hub_presets.py#L49): The module defaults to a hub at bellehumeur-engineering.com. Once a user connects, images, study metadata, and identifiers published through the hub leave the computer and are stored on the author's server. The help text mentions the cloud hub but does not warn that clinical data may leave the institution. This is a data-egress concern that needs explicit informed consent.
  ```
  DEFAULT_HUB_NAME = "SLICER-HUB-CLOUD-OIDC"
  ```
  Suggestion: Show a confirmation or disclosure dialog before the first connection to a non-local hub, state where data is stored and who operates it, and make the default a local hub unless the user opts in.

## Findings from some reviewers

### Blocking network download and pip install run on the GUI thread
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`WebSubInterface/Lib/HubServer.py:191`](https://github.com/mbellehumeur/SlicerWebSub/blob/9d40d011c3ef80546227a747538b9b927dd455dd/WebSubInterface/Lib/HubServer.py#L191): urlretrieve (~40 MB) plus zip extraction run on the main thread with qt.QApplication.processEvents() in the reporthook, and _ensure_hub_deps() performs a pip install synchronously in _on_start. Slicer's GUI will be unresponsive/re-entrant (processEvents during download allows re-entering slots) for the duration, unlike the module's otherwise thread-conscious hub client.
  ```
          progress = qt.QProgressDialog(
              _("Downloading spa-clients.zip…"),
              _("Cancel"),
              0,
              0,
              self._section,
  ```
  Suggestion: Use qt.QTimer-driven chunked download or a worker QThread with signals for progress, and run the dependency install off the main thread.

### Default hub preset points at an author-operated cloud server, and "Share my DICOMDB" can publish local DICOM/scene to it
minor; safety; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`WebSubInterface/Lib/hub_presets.py:28`](https://github.com/mbellehumeur/SlicerWebSub/blob/9d40d011c3ef80546227a747538b9b927dd455dd/WebSubInterface/Lib/hub_presets.py#L28): _on_connect sends the selected hub name and topic; with the default preset plus OIDC checked by default, clicking Connect opens a login against a third-party (author-run) IdP and the user's email becomes the hub topic there. If "Share my DICOMDB" is enabled, image_display/lib/local_dicom_worklist.py and live_scene_export.py send local DICOM study metadata and the whole Slicer scene to that server. Consent is present (confirmYesNoDisplay in Lib/ImageDisplayClient.py lines 597-610 and warnings in helpText), so this is not a silent exfiltration, but the UI does not make clear that the default cloud hub is a third-party service and that "share" implies PHI leaving the machine.
  ```
      # OIDC cloud hub (Fly bellehumeur-hub-oidc).
      "SLICER-HUB-CLOUD-OIDC": {
          "hub_endpoint": "https://oidc.bellehumeur-engineering.com/api/hub",
  ```
  Suggestion: Make the local SLICER-HUB preset the default, or label the cloud presets in the combo box as third-party/experimental services and require an explicit opt-in the first time a remote hub is used; state in the share dialog that data is stored on the remote operator's server.

### Module can send study and user data to a remote demo hub with open mock login when OIDC is unchecked
minor; safety; raised by haiku
- **haiku** (minor, medium confidence, quote verified) [`WebSubInterface/WebSubInterface.py:39`](https://github.com/mbellehumeur/SlicerWebSub/blob/9d40d011c3ef80546227a747538b9b927dd455dd/WebSubInterface/WebSubInterface.py#L39): Hub presets in Lib/hub_presets.py point to bellehumeur-engineering.com. When the user selects the mock preset, topics and any images or worklist data shared through the hub leave the computer, and the server does not authenticate the topic. The behavior is documented and requires explicit user selection, with OIDC as the default, so it is not a concealed transmission. It is still a privacy risk for clinical data.
  ```
  <code>SLICER-HUB-CLOUD</code> with <b>OIDC</b> unchecked uses open mock login (anyone can mint any topic). Keep it for demos without real PHI; prefer OIDC
  ```
  Suggestion: Show a warning in the UI when a mock cloud preset is selected and when images are being published, and make the PHI caveat visible in the module, not only in helpText.

### SPA clients are written into the installed extension directory
minor; soundness; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`WebSubInterface/Lib/install_spa_zip.py:109`](https://github.com/mbellehumeur/SlicerWebSub/blob/9d40d011c3ef80546227a747538b9b927dd455dd/WebSubInterface/Lib/install_spa_zip.py#L109): hub_dir() resolves to <extension install dir>/WebSubInterface/hub, so "Download SPA clients…" modifies the installed extension. On system-wide installs (Program Files on Windows, read-only Slicer installs) this fails with a permission error, and any extension update wipes the downloaded clients. The old folder is deleted before copying, so a partial copy leaves the hub without that client.
  ```
      dest = hub / folder
      if dest.exists():
          shutil.rmtree(dest)
  ```
  Suggestion: Install SPA clients into a user-writable location (e.g. under the module's QSettings/AppData dir or a user-chosen folder) and point HUB_WEBSITE_ROOT-like resolution there; copy into a temp dir then atomically swap.

### SPA clients zip is downloaded and installed without any integrity check
minor; safety; raised by deepseek, haiku
- **deepseek** (minor, medium confidence, quote verified) [`WebSubInterface/Lib/HubServer.py:233`](https://github.com/mbellehumeur/SlicerWebSub/blob/9d40d011c3ef80546227a747538b9b927dd455dd/WebSubInterface/Lib/HubServer.py#L233): JavaScript bundles are fetched over HTTPS from a GitHub release and installed into hub/ with no hash/signature verification; a compromised release asset (or a hijacked repo/account) would be served to users' browsers with the hub origin, including the admin portal. Extraction is reasonably hardened (allowlisted folder names, .py/.exe/.sh suffixes denied, safe_zip with Zip Slip and size caps), and `_replace_spa_folder` only rmtree's the known SPA folders.
  ```
              urlretrieve(SPA_CLIENTS_ZIP_URL, tmp_path, reporthook=_reporthook)
              if cancelled["value"]:
                  raise InterruptedError("download cancelled")
  ```
  Suggestion: Pin the expected SHA-256 of spa-clients.zip (or a signed checksum file) and abort on mismatch; consider bundling the release checksum in the extension.
- **haiku** (minor, medium confidence, quote verified) [`WebSubInterface/Lib/HubServer.py:233`](https://github.com/mbellehumeur/SlicerWebSub/blob/9d40d011c3ef80546227a747538b9b927dd455dd/WebSubInterface/Lib/HubServer.py#L233): The user confirms the download, but the zip comes from the 'spa-clients' release tag, which can be replaced. It is extracted into the hub folder and its HTML/JS is served from the local hub and the Slicer-embedded worklist. No SHA-256 pin is checked, so a tampered release would run in the user's browser. The impact is limited to the SPA folders (the install code is allowlisted) and it requires a compromised release.
  ```
  urlretrieve(SPA_CLIENTS_ZIP_URL, tmp_path, reporthook=_reporthook)
  ```
  Suggestion: Pin and verify a SHA-256 of spa-clients.zip before installing, or publish an immutable release asset and document its hash.

### live_scene_export prepends guessed on-disk directories to Slicer's sys.path
minor; environment; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`WebSubInterface/image_display/lib/live_scene_export.py:59`](https://github.com/mbellehumeur/SlicerWebSub/blob/9d40d011c3ef80546227a747538b9b927dd455dd/WebSubInterface/image_display/lib/live_scene_export.py#L59): On LiveScene export the code probes developer-looking locations (~/src/pw46/SlicerLive/LiveStory, ~/slicer/..., SlicerHome/../SlicerLive/LiveStory) and inserts the first existing one at sys.path[0] in the Slicer process, importing LiveStoryLib from there. Prepending puts any files in those directories ahead of stdlib/site-packages for all later imports; appending would be safer and matches the approach in Lib/repo_paths.py.
  ```
          if path not in __import__("sys").path:
              __import__("sys").path.insert(0, path)
          try:
              from LiveStoryLib.serialize_mrson import serialize_mrson
  ```
  Suggestion: Use sys.path.append (as repo_paths.ensure_monorepo_import_paths does) or import via importlib with an explicit file path instead of modifying sys.path[0].

### ANTHROPIC_API_KEY env reads are an intentional hub-side feature, not exfiltration
info; safety; raised by deepseek
- **deepseek** (info, high confidence, quote verified) [`WebSubInterface/hub/idc_nl_anthropic.py:236`](https://github.com/mbellehumeur/SlicerWebSub/blob/9d40d011c3ef80546227a747538b9b927dd455dd/WebSubInterface/hub/idc_nl_anthropic.py#L236): The key belongs to whoever runs the hub (standalone/Azure deployment); it is used to call the Anthropic API from /api/hub/idc-nl/search and /api/hub/translate, which are Bearer-gated (hub/Lib/routes/idc.py). Prompts (NL queries, segment labels) do go to Anthropic's cloud — expected for this feature and only active when the operator sets the variable. Same pattern in hub/segment_label_translate.py:109. Looks like a legitimate documented feature, not deliberate concealment.
  ```
      api_key = str(os.getenv("ANTHROPIC_API_KEY") or "").strip()
      if not api_key:
          raise RuntimeError(
              "ANTHROPIC_API_KEY is not configured on the Slicer hub"
          )
  ```
  Suggestion: Document in the module README that enabling ANTHROPIC_API_KEY sends user queries/label text to Anthropic.

### Anthropic API key is read server-side only (automatic-check hit reviewed, looks benign)
info; safety; raised by haiku
- **haiku** (info, medium confidence, quote verified) [`WebSubInterface/hub/idc_nl_anthropic.py:67`](https://github.com/mbellehumeur/SlicerWebSub/blob/9d40d011c3ef80546227a747538b9b927dd455dd/WebSubInterface/hub/idc_nl_anthropic.py#L67): The three ANTHROPIC_API_KEY reads (idc_nl_anthropic.py:67 and :236, segment_label_translate.py:109) belong to the hub service, which runs in the cloud or in a separate process. The key is not stored in the catalog or the module and is not sent to the Slicer client. The natural-language query is sent to Anthropic when the hub's IDC feature is used, which is a user-initiated request. I found no concealed behavior.
  ```
  return bool(str(os.getenv("ANTHROPIC_API_KEY") or "").strip())
  ```
  Suggestion: Document in the hub README that user IDC prompts are forwarded to Anthropic.

### Catalog entry uses branch main while the reviewed commit is 9d40d01
info; packaging; raised by deepseek
- **deepseek** (info, high confidence, quote verified) [`CMakeLists.txt:13`](https://github.com/mbellehumeur/SlicerWebSub/blob/9d40d011c3ef80546227a747538b9b927dd455dd/CMakeLists.txt#L13): The entry pins scm_revision "main" rather than the reviewed commit, so future builds may not match the code reviewed here (branch references are permitted by index policy). Everything else in the entry (category, build_subdirectory ".", empty build_dependencies matching EXTENSION_DEPENDS "NA", tier 1) is consistent with the source tree I read.
  ```
  set(EXTENSION_DEPENDS "NA")
  ```
  Suggestion: Consider pinning to a tag/commit for reproducibility; not a blocker.

### Module state kept in QSettings rather than a parameter node
info; soundness; raised by deepseek
- **deepseek** (info, high confidence, quote verified) [`WebSubInterface/Lib/ImageDisplayClient.py:344`](https://github.com/mbellehumeur/SlicerWebSub/blob/9d40d011c3ef80546227a747538b9b927dd455dd/WebSubInterface/Lib/ImageDisplayClient.py#L344): Hub name, topic, OIDC and share flags persist in QSettings instead of a MRML parameter node, so they are not captured in scenes/CLI and cannot be driven programmatically. Acceptable for a connection UI, but note it diverges from the Slicer parameter-node convention.
  ```
      def _save_settings(self) -> None:
          settings = qt.QSettings()
          settings.beginGroup(_SETTINGS_GROUP)
  ```
  Suggestion: Optionally expose a module parameter node for CLI/scripted use.

### Slicer sys.path extended when the module UI opens (append only)
info; environment; raised by deepseek
- **deepseek** (info, high confidence, quote verified) [`WebSubInterface/Lib/repo_paths.py:31`](https://github.com/mbellehumeur/SlicerWebSub/blob/9d40d011c3ef80546227a747538b9b927dd455dd/WebSubInterface/Lib/repo_paths.py#L31): Called from WebSubInterfaceWidget.__init__ and before the SPA install, so users who never open the module are unaffected, and paths are appended rather than prepended. Note image_display/lib contains generic module names (safe_zip, filename_policy, imaging_study_context) that could be shadow-imported by other extensions — appending mitigates but does not eliminate it.
  ```
      root = repo_root()
      extras = (
          root / "python_client" / "src",
          root / "image_display" / "lib",
      )
  ```
  Suggestion: Consider a package prefix (e.g. image_display.lib.safe_zip relative imports) so generic module names never sit at the top level of sys.path.

### Third-party SPA bundles are downloaded, not vendored; their licenses are not shipped
info; license; raised by deepseek
- **deepseek** (info, medium confidence, quote verified) [`WebSubInterface/Lib/HubServer.py:33`](https://github.com/mbellehumeur/SlicerWebSub/blob/9d40d011c3ef80546227a747538b9b927dd455dd/WebSubInterface/Lib/HubServer.py#L33): The extension itself is MIT and its runtime dependencies are permissive, but the worklist/OHIF/SlicerLive/slim bundles installed at runtime are third-party builds whose licenses and notices are not included in the extension; the acknowledgementText credits them. Distribution terms of the release asset were not verifiable from this repository.
  ```
  SPA_CLIENTS_ZIP_URL = (
      "https://github.com/mbellehumeur/SlicerWebSub/releases/download/"
      "spa-clients/spa-clients.zip"
  )
  ```
  Suggestion: Ship the third-party LICENSE/NOTICE files inside spa-clients.zip and surface them in the hub README.

### pip installs are action-time and confirmed; package list does not touch Slicer-bundled pins or torch
info; environment; raised by deepseek
- **deepseek** (info, high confidence, quote verified, other lines) [`WebSubInterface/Lib/python_deps.py:70`](https://github.com/mbellehumeur/SlicerWebSub/blob/9d40d011c3ef80546227a747538b9b927dd455dd/WebSubInterface/Lib/python_deps.py#L70): The 5.11+ path uses slicer.packaging.pip_ensure(reqs, requester=...) and the legacy path shows a Yes/No dialog before calling slicer.util.pip_install; Resources/requirements.txt lists only fastapi, uvicorn[standard], python-multipart, aiohttp, psutil, PyJWT[crypto] with >= constraints — no torch, no exact pins of numpy/scipy/pydicom/vtk.
  ```
      if not slicer.util.confirmYesNoDisplay(
          _(
              "WebSubInterface needs packages that are not installed in this Slicer "
              "Python environment:\n\n{packages}\n\n"
  ```
  Suggestion: None required; keep the requirements list free of Slicer-bundled pins.

### pip installs happen only after confirmation (automatic-check hit reviewed)
info; environment; raised by haiku
- **haiku** (info, high confidence, quote verified) [`WebSubInterface/Lib/python_deps.py:80`](https://github.com/mbellehumeur/SlicerWebSub/blob/9d40d011c3ef80546227a747538b9b927dd455dd/WebSubInterface/Lib/python_deps.py#L80): The pip call is preceded by confirmYesNoDisplay and only runs from the Start action in HubServer._on_start. The packages are not Slicer-bundled ones and are not pinned. This is the correct pattern.
  ```
  slicer.util.pip_install(pip_spec)
  ```
  Suggestion: None required.


## Reviewer summaries

### DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`): minor issues
Large, unusually mature extension: MIT licensed, real offline CTest suite, extensive docs, and careful local-hub hardening (loopback bind, random admin/JWT tokens, path-traversal-safe zip handling, allowlisted download proxy). No hidden payloads, eval/exec, or de-obfuscation found; ANTHROPIC_API_KEY usage is an intentional, documented hub-side feature. Concerns are: the module defaults to an author-operated cloud hub (oidc.bellehumeur-engineering.com) with OIDC prefilled, and the "Share my DICOMDB" option can publish local DICOM worklist/scene to that server (consent dialog exists); Slicer's sys.path is mutated at module open and, in one path, dirs are prepended; the SPA zip is downloaded without integrity verification and installed into the extension's install directory. No blocking security issue found; review of workflows/SPA payloads is incomplete.
Not checked: The GitHub Actions workflows (.github/workflows/publish-hub-image.yml, publish-spa-clients.yml) were not read; they gate the docker images and the spa-clients.zip that users download at runtime, so their trust model (secrets, pull_request_target, unverified build inputs) is unverified.; The 21 files under WebSubInterface/Testing/Python were not read; I did not verify that every test script listed in Testing/Python/CMakeLists.txt (hub/test_admin_access.py, image_display/test_safe_zip_extract.py, ...) exists, nor that the CTest suite passes.; hub/Lib/oauth_tokens.py, routes/oauth.py, routes/admin.py, routes/bind_ws.py, binary_publish.py and the remaining ~25 hub Lib files were not reviewed line by line; that is a substantial part of the server-side attack surface (token validation, admin gating, WebSocket bind, payload store).; python_client/src/hub_client/client.py and oidc_browser.py were not read, so the client-side token handling (loopback OIDC redirect, token storage) is unreviewed.; hub/docs/oidc.md and hub/README.md were not read, so I could not confirm which identity provider stands behind oidc.bellehumeur-engineering.com or what data the author's hosted hub retains.; No build was attempted; I could not confirm that the extension configures/builds against current Slicer, nor that CMake install() rules produce a loadable module on all platforms.; The scm_revision "main" branch tip could not be resolved to confirm it equals commit 9d40d011c3ef80546227a747538b9b927dd455dd.
Questions for the author: Which identity provider backs oidc.bellehumeur-engineering.com, what data does the hosted hub store, and how long is it retained? Can the module make clear in the UI that the cloud hub presets are third-party services?; Would you make the local SLICER-HUB the default preset, or gate the first use of a remote hub behind an explicit consent dialog?; Can the spa-clients.zip download be pinned to a published SHA-256 (or signed checksum) and installed into a user-writable directory instead of the extension install tree?; Can the entity import in image_display/lib/live_scene_export.py use sys.path.append or importlib instead of sys.path.insert(0, ...) so other modules cannot be shadowed?

### Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`): no concerns
The WebSubInterface extension is well-structured, follows Slicer scripted module conventions, and implements robust local hub management, WebSub messaging clients, and testing. All safety, environment, packaging, license, soundness, and utility criteria are fully met. 🟢 Recommend merge
Not checked: Execution of automated tests against a live Slicer build (verified statically via CTest registration and offline python scripts)

### Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`): minor issues
I found no blocking safety, environment, or packaging defects in the files I read. Dependency installation is confirmed by the user before pip runs, the local hub binds to 127.0.0.1 with per-session secrets, the SPA download is confirmed and extracted through an allowlist and a zip-slip-safe extractor, and the CMake install rules cover the imported Python files. Remaining concerns: the SPA bundle is downloaded from a moving GitHub release with no checksum, the module can send study data to a demo cloud hub that uses open mock login, and bundled third-party SPA licenses were not verified. I rate the submission minor issues, with the bundle-integrity and license evidence still to be provided. Evidence came from the files listed in not_checked; the rest of the hub, the image_display client and the bundled SPA assets were not read.
Not checked: The hub routes (hub/Lib/routes/*.py), oauth_tokens.py, hub_api.py and admin.py were not read in full, so the auth and conference logic was only spot-checked through state.py, publish.py and http_util.py.; image_display/lib/*.py and Lib/ImageDisplayClient.py were not read; network and data-sending behavior of the image display client is unverified.; python_client/src/hub_client/oidc_browser.py (browser OIDC login) was not read.; The contents of spa-clients.zip and the licenses of the bundled SPAs (OHIF, SlicerLive, slim, worklist) were not available; no license file for them was checked.; The git commit 9d40d01 and the catalog scm_revision 'main' were not resolved; CI results and the Testing scripts were not run or reviewed.; The hub/scripts build tools, Dockerfiles, deploy scripts and the .github workflows were not reviewed.; Nothing was executed; the findings are based only on static reading.
Questions for the author: Please publish a SHA-256 for spa-clients.zip and verify it in HubServer before extraction, or use an immutable release asset.; Which licenses apply to the bundled SPA clients (OHIF, SlicerLive, slim, worklist) inside spa-clients.zip? Please add them to the repository.; Will the mock cloud preset (SLICER-HUB-CLOUD) remain selectable in the production build, and will it show a warning about data leaving the computer?; Please pin scm_revision to a commit SHA in the catalog entry so the reviewed source is fixed.

