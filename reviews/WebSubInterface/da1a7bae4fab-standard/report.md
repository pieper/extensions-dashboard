# AI review: WebSubInterface

> **AI-generated review, not yet checked by a maintainer.** Several AI models (listed below) read this extension's source as text; nothing was run. Findings can be wrong. Quotes were checked automatically against the source; anything marked *unverified* may be invented. A Slicer maintainer's verdict, when there is one, is shown on the dashboard.

- Source: https://github.com/mbellehumeur/SlicerWebSub.git at commit `da1a7bae4fabcbd22450e5f343b95d61accb342c`
- Context: pull request 2466 to the Extensions Index
- Panel: standard (Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`), Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`), DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`), Claude Haiku 5.5, code only (`anthropic/claude-haiku-5.5`))
- Reviewed 2026-12-12T19:40:28Z; cost $0.14

## Overall

| Criterion | deepseek | flash-lite | haiku |
|---|---|---|---|
| safety | minor | ok | minor |
| environment | ok | ok | minor |
| packaging | concern | ok | concern |
| license | ok | ok | ok |
| soundness | minor | ok | minor |
| utility | ok | ok | ok |
| **overall** | needs fixes | no concerns | needs fixes |

## What each reviewer says the extension does

- **deepseek**: A WebSub/FHIRcast-style messaging hub (FastAPI server, runnable embedded from Slicer or standalone) plus a 3D Slicer "Image Display" client that subscribes to hub topics, loads studies on imagingstudy-open events, and supports conferencing, DICOM-DB sharing and file transfer. It targets researchers and educators building interoperable imaging workflows (IHE IRA, IDC worklists, classroom sessions).
- **flash-lite**: WebSubInterface provides a 3D Slicer scripted module and standalone infrastructure that connects 3D Slicer users to WebSub hubs, image displays, conferencing tools, and AI orchestrators.
- **haiku**: Slicer WebSub is a scripted Slicer module that connects Slicer to a WebSub/WebSocket messaging hub for image display, worklists, conferences and related clients. It can start a loopback-only local FastAPI hub in Slicer's Python and download and install browser client bundles (SPA clients) on user request, for clinicians, educators and developers working with DICOM-linked workflows.

## Automatic checks (no AI; no vote removes these)

- **check**: Reads an access token or API key from the environment, [`WebSubInterface/hub/idc_nl_anthropic.py:67`](https://github.com/mbellehumeur/SlicerWebSub/blob/da1a7bae4fabcbd22450e5f343b95d61accb342c/WebSubInterface/hub/idc_nl_anthropic.py#L67): `return bool(str(os.getenv("ANTHROPIC_API_KEY") or "").strip())`
- **check**: Reads an access token or API key from the environment, [`WebSubInterface/hub/idc_nl_anthropic.py:236`](https://github.com/mbellehumeur/SlicerWebSub/blob/da1a7bae4fabcbd22450e5f343b95d61accb342c/WebSubInterface/hub/idc_nl_anthropic.py#L236): `api_key = str(os.getenv("ANTHROPIC_API_KEY") or "").strip()`
- **check**: Reads an access token or API key from the environment, [`WebSubInterface/hub/segment_label_translate.py:109`](https://github.com/mbellehumeur/SlicerWebSub/blob/da1a7bae4fabcbd22450e5f343b95d61accb342c/WebSubInterface/hub/segment_label_translate.py#L109): `api_key = str(os.getenv("ANTHROPIC_API_KEY") or "").strip()`
- **note**: Code files no reviewer read (63 of 97 code files), [`WebSubInterface/Lib/ConferenceDialog.py`](https://github.com/mbellehumeur/SlicerWebSub/blob/da1a7bae4fabcbd22450e5f343b95d61accb342c/WebSubInterface/Lib/ConferenceDialog.py): `WebSubInterface/Lib/ConferenceDialog.py, WebSubInterface/Testing/Python/run_live_smokes.py, WebSubInterface/Testing/Python/common/__init__.py, WebSubInterface/T`

## Found only when comments and documentation were hidden

A reviewer that saw the code without comments, docstrings or documentation raised these; the others did not. Prose that contradicts the code is a warning sign.

- **haiku-code** (major, medium confidence, quote verified) [`WebSubInterface/hub/Lib/state.py:139`](https://github.com/mbellehumeur/SlicerWebSub/blob/da1a7bae4fabcbd22450e5f343b95d61accb342c/WebSubInterface/hub/Lib/state.py#L139): The hub server requests a URL supplied by the subscriber, and the topic and secret are inserted into the query string without encoding. If the hub is internet-facing, a subscriber could make it send requests to internal addresses. Publish fan-out also POSTs to sub['callback'] (publish.py lines 210-220). I did not confirm which unauthenticated routes reach check_subscription_request, so the reachability is uncertain.
  ```
  challenge_url = f"{callback}?hub.challenge={secret}&hub.topic={topic}"
   req = urllib.request.Request(challenge_url)
   with urllib.request.urlopen(req, timeout=5) as response:
  ```
  Suggestion: Validate callback schemes and hosts (block private and link-local ranges), URL-encode the query parameters, and restrict callback use to the intended channel.

## Disagreements (start here)

### D1. Rating of packaging
rating dispute; category packaging; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by majority: concern (2 of 3)**
Ratings: deepseek concern, flash-lite ok, haiku concern
- haiku on re-check: **rating concern**: The packaging rule is violated. WebSubInterface/Lib/HubServer.py:239 does `from .install_spa_zip import install_spa_clients_from_zip`, but WebSubInterface/CMakeLists.txt:4-14 lists only WebSubInterface.py, Lib/HubServer.py, Lib/ImageDisplayClient.py, Lib/ConferenceDialog.py, Lib/hub_presets.py, Lib/conference.py, Lib/python_deps.py, Lib/repo_paths.py and Lib/__init__.py. Lib/install_spa_zip.py is not in that list, and no other install rule covers Lib/. The `install(DIRECTORY ...)` rules at lines 66-89 cover hub/, python_client/ and image_display/lib only. So the installed module is missing a file it imports. The import is inside a function, so the module still loads. The failure shows up only when the user clicks 'Download SPA clients…': the ImportError is caught by the generic `except Exception` at HubServer.py:249-252 and shown as 'SPA download failed'. That is a broken feature, not a load failure, so I rate it major and the packaging criterion concern. Deepseek and haiku are right on the rating. Flash-lite's 'ok' does not hold. Real but limited: this is a feature-level defect, not blocking.
- flash-lite on re-check: **rating ok**: Checked WebSubInterface/CMakeLists.txt: CMake properly lists all Python scripts in MODULE_PYTHON_SCRIPTS, resources, and explicitly installs directories like hub, python_client, and image_display with appropriate excludes. Packaging is fully correct and works as expected.
- deepseek on re-check: **rating concern**: The module's CMake script list omits a Python file that the module imports at runtime. WebSubInterface/CMakeLists.txt lines 4-14 list MODULE_PYTHON_SCRIPTS as WebSubInterface.py, Lib/HubServer.py, Lib/ImageDisplayClient.py, Lib/ConferenceDialog.py, Lib/hub_presets.py, Lib/conference.py, Lib/python_deps.py, Lib/repo_paths.py, Lib/__init__.py — Lib/install_spa_zip.py is absent, and no other install() rule covers it (the only install(DIRECTORY ...) rules are for hub/, python_client/, image_display/lib and image_display/run_image_display.py, lines 66-89). Yet WebSubInterface/Lib/HubServer.py line 239 does 'from .install_spa_zip import install_spa_clients_from_zip' inside the 'Download SPA clients' handler, which the module help text advertises (WebSubInterface.py lines 44-46: 'Click <b>Download SPA clients…</b> to fetch <code>spa-clients.zip</code>'). In an installed (catalog-built) extension that import raises ModuleNotFoundError, so the documented SPA-client download/install path fails for every user; in a source checkout it works, which is why it is easy to miss. This is a real packaging defect (rubric: 'CMake installs every Python file the modules import'), but it does not prevent 


## Findings all reviewers agree on

### Lib/install_spa_zip.py is imported but not installed by CMake
major; packaging; raised by deepseek, flash-lite, haiku
- **deepseek** (major, high confidence, quote verified) [`WebSubInterface/CMakeLists.txt:11`](https://github.com/mbellehumeur/SlicerWebSub/blob/da1a7bae4fabcbd22450e5f343b95d61accb342c/WebSubInterface/CMakeLists.txt#L11): WebSubInterface/Lib contains 9 Python files, but MODULE_PYTHON_SCRIPTS lists only 8 of them plus WebSubInterface.py: install_spa_zip.py is absent. HubServer.py:239 does `from .install_spa_zip import install_spa_clients_from_zip` inside _on_download_spas, so in an installed extension the documented "Download SPA clients…" button raises ImportError (caught by the generic `except Exception` and shown as "SPA download failed"). The feature that the module help text (WebSubInterface.py:44-47) tells users to run first for the local-hub workflow is broken in the packaged build.
  ```
      Lib/python_deps.py
      Lib/repo_paths.py
      Lib/__init__.py
      )
  ```
  Suggestion: Add `Lib/install_spa_zip.py` to MODULE_PYTHON_SCRIPTS (and verify the installed tree contains it).
- **flash-lite** (minor, medium confidence, quote verified) [`WebSubInterface/CMakeLists.txt:4`](https://github.com/mbellehumeur/SlicerWebSub/blob/da1a7bae4fabcbd22450e5f343b95d61accb342c/WebSubInterface/CMakeLists.txt#L4): WebSubInterface/CMakeLists.txt lists python scripts under Lib/, but Lib/install_spa_zip.py is imported in Lib/HubServer.py without being listed in MODULE_PYTHON_SCRIPTS or installed explicitly by CMake (though hub/ and python_client/ directories are installed separately, Lib/install_spa_zip.py resides directly in Lib/). Depending on CPack packaging rules or source checkouts, this could lead to a missing module error when downloading SPA clients if not packaged by the CMake install target.
  ```
      set(MODULE_PYTHON_SCRIPTS
        WebSubInterface.py
        Lib/HubServer.py
        Lib/ImageDisplayClient.py
        Lib/ConferenceDialog.py
        Lib/hub_presets.py
  ```
  Suggestion: Add Lib/install_spa_zip.py to MODULE_PYTHON_SCRIPTS in WebSubInterface/CMakeLists.txt.
- **haiku** (major, high confidence, quote verified) [`WebSubInterface/CMakeLists.txt:4`](https://github.com/mbellehumeur/SlicerWebSub/blob/da1a7bae4fabcbd22450e5f343b95d61accb342c/WebSubInterface/CMakeLists.txt#L4): HubServer.py:239 runs `from .install_spa_zip import install_spa_clients_from_zip` inside the 'Download SPA clients' handler. The file is not listed in MODULE_PYTHON_SCRIPTS, so it is not installed. In a built extension the download succeeds and the install step then fails with ImportError. The generic `except Exception` in HubServer.py reports this as a download failure, so users cannot install the browser clients.
  ```
  set(MODULE_PYTHON_SCRIPTS
    WebSubInterface.py
    Lib/HubServer.py
    Lib/ImageDisplayClient.py
    Lib/ConferenceDialog.py
  ```
  Suggestion: Add Lib/install_spa_zip.py to MODULE_PYTHON_SCRIPTS, and check the other Lib modules imported indirectly by ImageDisplayClient.py against the list.


## Findings from some reviewers

### Default preset sends user topic and events to an author-operated cloud hub
minor; safety; raised by deepseek, haiku
- **deepseek** (minor, medium confidence, quote verified) [`WebSubInterface/Lib/hub_presets.py:29`](https://github.com/mbellehumeur/SlicerWebSub/blob/da1a7bae4fabcbd22450e5f343b95d61accb342c/WebSubInterface/Lib/hub_presets.py#L29): The default hub preset (DEFAULT_HUB_NAME = "SLICER-HUB-CLOUD-OIDC") points at an author-operated cloud hub, and the module help text steers users there first. Connecting is an explicit user action and the DICOM-DB sharing checkbox defaults to off (ImageDisplayClient.py:364-371), but a user who clicks Connect sends their IdP email topic and subsequent event payloads to a third-party server. This is disclosed in the help text, so it is a transparency point rather than a hidden transfer.
  ```
      "SLICER-HUB-CLOUD-OIDC": {
          "hub_endpoint": "https://oidc.bellehumeur-engineering.com/api/hub",
  ```
  Suggestion: Make the local hub the default preset, or state in the UI that the default preset is a third-party cloud service.
- **haiku** (minor, medium confidence, quote verified) [`WebSubInterface/Lib/hub_presets.py:48`](https://github.com/mbellehumeur/SlicerWebSub/blob/da1a7bae4fabcbd22450e5f343b95d61accb342c/WebSubInterface/Lib/hub_presets.py#L48): The default hub is a third-party server (oidc.bellehumeur-engineering.com). Once the user clicks Connect and publishes, study metadata and possibly image payloads leave the machine. The help text describes this, but the default is not explicit opt-in for clinical data. The cloud hub is an author-run service, and the module does not state where data is stored or retained.
  ```
  # Default to OIDC cloud (real IdP topic bind). Mock cloud remains available.
  DEFAULT_HUB_NAME = "SLICER-HUB-CLOUD-OIDC"
  ```
  Suggestion: Show a clear data-transfer notice before the first cloud connection, and state the data-handling policy in the README.

### Downloaded SPA bundle is not integrity-verified
minor; safety; raised by deepseek, haiku
- **deepseek** (minor, high confidence, quote verified) [`WebSubInterface/Lib/HubServer.py:231`](https://github.com/mbellehumeur/SlicerWebSub/blob/da1a7bae4fabcbd22450e5f343b95d61accb342c/WebSubInterface/Lib/HubServer.py#L231): The module downloads spa-clients.zip from a GitHub release and installs HTML/JS that the local hub then serves to the user's browser. This is opt-in (confirmOkCancelDisplay at HubServer.py:178) and the installer is careful: install_spa_zip.py rejects non-allowlisted top-level folders, denies .py/.exe/.dll/.sh suffixes and uses safe_extract_zip (Zip-Slip and size caps). Residual risk is that the archive is not integrity-checked (no hash/signature) and the release tag is mutable, so a compromised release would deliver arbitrary JS to the user's browser. Not concealed, but worth pinning.
  ```
              urlretrieve(SPA_CLIENTS_ZIP_URL, tmp_path, reporthook=_reporthook)
  ```
  Suggestion: Pin the release asset by hash (or a fixed release tag) and verify it before extraction.
- **haiku** (minor, medium confidence, quote verified) [`WebSubInterface/Lib/HubServer.py:231`](https://github.com/mbellehumeur/SlicerWebSub/blob/da1a7bae4fabcbd22450e5f343b95d61accb342c/WebSubInterface/Lib/HubServer.py#L231): After the user confirms, the module downloads spa-clients.zip from a fixed GitHub release URL and extracts it into the hub folder, which is then served on loopback. There is no checksum or signature check. The install code (install_spa_zip.py) allows only static files and rejects .py and executable types, so the risk is limited to malicious JavaScript served to the local browser, not to Python execution.
  ```
  urlretrieve(SPA_CLIENTS_ZIP_URL, tmp_path, reporthook=_reporthook)
              if cancelled["value"]:
                  raise InterruptedError("download cancelled")
  ```
  Suggestion: Pin a SHA-256 for the expected archive and verify it before extraction, or document the trust model in the confirmation dialog.

### Hardcoded fallback JWT secret accepted in mock mode
minor; safety; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`WebSubInterface/hub/Lib/oauth_tokens.py:20`](https://github.com/mbellehumeur/SlicerWebSub/blob/da1a7bae4fabcbd22450e5f343b95d61accb342c/WebSubInterface/hub/Lib/oauth_tokens.py#L20): If HUB_JWT_SECRET is unset, the hub signs and accepts HS256 session tokens with a hardcoded public secret; assert_oidc_runtime_config only rejects this in oidc mode. A standalone hub started in mock mode on a shared machine therefore accepts tokens anyone can forge. The Slicer module always generates a random secret (HubServer.py:330, 343), so extension users are not affected.
  ```
  JWT_INSECURE_DEFAULT_SECRET = "slicer-hub-dev-secret-change-me"
  ```
  Suggestion: Refuse to start (or log a loud warning) when the default JWT secret is used outside loopback.

### Hub trusts proxy headers from any host by default
minor; safety; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`WebSubInterface/hub/hub.py:226`](https://github.com/mbellehumeur/SlicerWebSub/blob/da1a7bae4fabcbd22450e5f343b95d61accb342c/WebSubInterface/hub/hub.py#L226): The hub trusts X-Forwarded-* headers from any peer by default, and CORS defaults to `*` (env.py:29-31). For the embedded hub this is harmless because HubServer.py:339 forces `--host 127.0.0.1`, but a user who runs hub.py with `--host 0.0.0.0` (the docstring at hub.py:275 suggests this for Docker/cloud) gets an open hub whose client IPs and redirect origins are attacker-controlled. OIDC mode does guard the redirect base via HUB_PUBLIC_BASE_URL (public_url.py:42-50), which limits the impact.
  ```
      _proxy_trusted_hosts = os.environ.get("HUB_PROXY_TRUSTED_HOSTS", "*").strip() or "*"
  ```
  Suggestion: Default HUB_PROXY_TRUSTED_HOSTS to loopback and require an explicit opt-in for wildcard proxy trust.

### Mock OAuth hub started locally, with browser-readable login endpoint
minor; soundness; raised by haiku
- **haiku** (minor, low confidence, quote verified) [`WebSubInterface/Lib/HubServer.py:339`](https://github.com/mbellehumeur/SlicerWebSub/blob/da1a7bae4fabcbd22450e5f343b95d61accb342c/WebSubInterface/Lib/HubServer.py#L339): The embedded hub runs with HUB_AUTH_MODE=mock, where /oauth/login mints a token for any topic. It binds to loopback and sets CORS to localhost origins, which limits cross-origin reads. Other local processes can still mint tokens, and the module does not warn about this.
  ```
  proc.setArguments([script, "--host", "127.0.0.1", "--port", str(port)])
  ```
  Suggestion: Mention in the UI that the local hub is a mock-auth development server for local use only.

### SPA download blocks the GUI thread with processEvents pumping
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified, other lines) [`WebSubInterface/Lib/HubServer.py:231`](https://github.com/mbellehumeur/SlicerWebSub/blob/da1a7bae4fabcbd22450e5f343b95d61accb342c/WebSubInterface/Lib/HubServer.py#L231): The ~40 MB download runs synchronously on the GUI thread, pumping events from the reporthook. The UI stays responsive only because of processEvents, and cancellation is implemented by raising InterruptedError from inside the hook. It works but is the kind of long operation Slicer conventions put on a worker thread (e.g. a CLI or QProcess).
  ```
              urlretrieve(SPA_CLIENTS_ZIP_URL, tmp_path, reporthook=_reporthook)
  ```
  Suggestion: Move the download to a background thread/QProcess and marshal progress back to the GUI thread.

### SPA install writes into the read-only extension install directory
minor; soundness; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`WebSubInterface/Lib/install_spa_zip.py:140`](https://github.com/mbellehumeur/SlicerWebSub/blob/da1a7bae4fabcbd22450e5f343b95d61accb342c/WebSubInterface/Lib/install_spa_zip.py#L140): SPA clients are installed by deleting and rewriting folders inside the installed extension directory (qt-scripted-modules/WebSubInterface/hub/<client>). On system-wide Slicer installs (e.g. root-owned /opt or /usr paths) this write will fail with a permission error, and the failure surfaces only as a status label. The folders are module-created, so this is not user-data destruction, but it is a fragile install location.
  ```
      def _replace_spa_folder(hub: Path, folder: str, staging: Path, files: list[Path]) -> None:
          dest = hub / folder
          if dest.exists():
              shutil.rmtree(dest)
  ```
  Suggestion: Install SPA clients into a user-writable location (e.g. under the Slicer user settings/extension data dir) and point the hub at it via HUB_WEBSITE_ROOT-style config.

### scm_revision points to a moving branch
minor; packaging; raised by haiku; **quote not found in source**
- **haiku** (minor, medium confidence, quote quote not found) [`WebSubInterface/CMakeLists.txt:1`](https://github.com/mbellehumeur/SlicerWebSub/blob/da1a7bae4fabcbd22450e5f343b95d61accb342c/WebSubInterface/CMakeLists.txt#L1): The catalog entry tracks the branch 'main' instead of a fixed commit, so the built extension can change without a catalog update. Branch references are allowed by policy, but the reviewed commit (da1a7bae) is not what the index builds from.
  ```
  "scm_revision": "main",
  ```
  Suggestion: Pin scm_revision to the reviewed commit, or accept that each index build will track main.

### ANTHROPIC_API_KEY reads are the operator's own key, not exfiltration
info; safety; raised by deepseek, haiku
- **deepseek** (info, high confidence, quote verified) [`WebSubInterface/hub/idc_nl_anthropic.py:236`](https://github.com/mbellehumeur/SlicerWebSub/blob/da1a7bae4fabcbd22450e5f343b95d61accb342c/WebSubInterface/hub/idc_nl_anthropic.py#L236): The three flagged env reads are the hub operator's own Anthropic key, used only by hub routes /api/hub/idc-nl/search and /api/hub/translate (routes/idc.py:230-351), which are Bearer-protected and return 503 when the key is unset. The Slicer module never sets ANTHROPIC_API_KEY, so nothing is sent to Anthropic unless the hub operator configures it. This looks like a legitimate BYO-key integration, not concealed credential harvesting; the only egress is the operator's prompt/label text to api.anthropic.com, which is documented in README/acknowledgement text.
  ```
      api_key = str(os.getenv("ANTHROPIC_API_KEY") or "").strip()
  ```
  Suggestion: Document in the module UI that enabling ANTHROPIC_API_KEY on a hub sends query/label text to Anthropic.
- **haiku** (info, high confidence, quote verified) [`WebSubInterface/hub/idc_nl_anthropic.py:236`](https://github.com/mbellehumeur/SlicerWebSub/blob/da1a7bae4fabcbd22450e5f343b95d61accb342c/WebSubInterface/hub/idc_nl_anthropic.py#L236): The key is read from the process environment only when the optional IDC Claude feature is used. It is not hard-coded or logged, and the user's prompt is sent to Anthropic only when that feature is invoked. This looks like an ordinary, declared optional integration. The same pattern appears at idc_nl_anthropic.py:67 and segment_label_translate.py:109.
  ```
  api_key = str(os.getenv("ANTHROPIC_API_KEY") or "").strip()
      if not api_key:
          raise RuntimeError(
  ```
  Suggestion: State in the docs that the key is required for the IDC Claude feature and that prompts are sent to Anthropic.

### Good documentation and offline tests; no clinical-use disclaimer
info; utility; raised by deepseek
- **deepseek** (info, high confidence, quote partly verified) [`WebSubInterface/Testing/Python/CMakeLists.txt:18`](https://github.com/mbellehumeur/SlicerWebSub/blob/da1a7bae4fabcbd22450e5f343b95d61accb342c/WebSubInterface/Testing/Python/CMakeLists.txt#L18): The extension ships a long README, per-module docs under WebSubInterface/docs/module/, in-module help text with a step-by-step quick test, and 13 offline CTest scripts registered from Testing/Python/CMakeLists.txt. Tier 1 is appropriate for a research/education messaging hub. No clinical-use disclaimer is present, which is acceptable for an informatics tool but worth stating given the medical-imaging context.
  ```
      hub/test_admin_access.py
      hub/test_admin_ws_token.py
  ```
  Suggestion: Add a short research/not-for-clinical-use note to the module help text.

### MIT license present and third-party components are credited
info; license; raised by deepseek
- **deepseek** (info, high confidence, quote verified) [`LICENSE.txt:1`](https://github.com/mbellehumeur/SlicerWebSub/blob/da1a7bae4fabcbd22450e5f343b95d61accb342c/LICENSE.txt#L1): LICENSE.txt is a standard MIT license covering the extension source, and the module acknowledgement text (WebSubInterface.py:64-114) credits the third-party projects it interoperates with (OHIF, SlicerLive, Slim, IDC, TotalSegmentator, nnU-Net). The browser clients are downloaded at runtime from a separate release rather than bundled, so their terms are not redistributed here; the Anthropic API is used with the operator's own key.
  ```
  MIT License
  
  Permission is hereby granted, free of charge, to any person obtaining a copy
  ```
  Suggestion: None required; optionally note the license of the downloaded spa-clients bundle in the download confirmation dialog.

### Package installation is action-time and confirmed, but uvicorn[standard] adds compiled extras
info; environment; raised by deepseek
- **deepseek** (info, high confidence, quote verified) [`WebSubInterface/Lib/python_deps.py:70`](https://github.com/mbellehumeur/SlicerWebSub/blob/da1a7bae4fabcbd22450e5f343b95d61accb342c/WebSubInterface/Lib/python_deps.py#L70): Dependencies (fastapi, uvicorn[standard], python-multipart, aiohttp, psutil, PyJWT[crypto]) are installed only from _on_start/_on_connect via ensure_module_python_deps, which uses slicer.packaging.pip_ensure on 5.11+ and otherwise shows an explicit confirm dialog before slicer.util.pip_install. Nothing is installed at import or startup, no torch, no pins/downgrades of Slicer-bundled packages, and no package that ships its own Qt or VTK. uvicorn[standard] does pull compiled extras (uvloop/httptools/watchfiles), which is a heavier footprint than strictly needed.
  ```
          if not slicer.util.confirmYesNoDisplay(
              _(
                  "WebSubInterface needs packages that are not installed in this Slicer "
  ```
  Suggestion: Consider plain `uvicorn` instead of `uvicorn[standard]` to reduce compiled extras in Slicer's Python.

### pip installs are confirmed by the user and limited to web-server packages
info; environment; raised by haiku
- **haiku** (info, high confidence, quote verified) [`WebSubInterface/Lib/python_deps.py:13`](https://github.com/mbellehumeur/SlicerWebSub/blob/da1a7bae4fabcbd22450e5f343b95d61accb342c/WebSubInterface/Lib/python_deps.py#L13): Installation runs only from the Start action and only after a confirmation dialog, so nothing is installed at import or startup. The packages do not include torch, Qt or VTK, and do not downgrade Slicer-bundled packages. The one auto-hint for pip_install is therefore benign.
  ```
  _FALLBACK_PIP_PACKAGES = (
      ("fastapi", "fastapi"),
      ("uvicorn[standard]", "uvicorn"),
  ```
  Suggestion: None required.


## Reviewer summaries

### DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`): needs fixes
A large but carefully written WebSub hub + Slicer Image Display client. No malicious or concealed behavior found: the embedded hub binds loopback only with per-session secrets, dependency installs are action-time and confirmed, and the SPA download is user-confirmed with an allowlisting, Zip-Slip-safe installer. The flagged ANTHROPIC_API_KEY reads are the hub operator's own key for documented, Bearer-protected routes. One real packaging defect: Lib/install_spa_zip.py is imported by HubServer.py but missing from MODULE_PYTHON_SCRIPTS, so the documented "Download SPA clients…" button breaks in the installed extension. Remaining items are minor (unverified download integrity, wildcard proxy trust, GUI-thread download).
Not checked: hub/Lib/routes/admin.py, oauth.py, hub_api.py, conference.py, payloads.py, samples.py — not read in full; admin/oauth authorization logic only inferred from http_util.py and oauth_tokens.py; hub/Lib/binary_publish.py, payload_store.py, filename_policy.py, hub_request.py, conference_logic.py, subscriptions.py — not read; WebSubInterface/Lib/ConferenceDialog.py and the remainder of ImageDisplayClient.py (lines 560-814) — not read; WebSubInterface/image_display/lib/* (16 files) other than safe_zip.py and part of image_display_client_load.py — not read; WebSubInterface/python_client/src/hub_client/* — not read; hub/Resources/admin.html and other bundled HTML/JS — not read; GitHub Actions workflows (.github/workflows/publish-hub-image.yml, publish-spa-clients.yml) — not read; The spa-clients.zip release asset contents and the SlicerWebSub-js / SlicerWebSub-workers sibling repositories — not accessible; Whether the referenced commit da1a7bae4fabcbd22450e5f343b95d61accb342c exists and matches the catalog entry's scm_revision "main" — could not verify without network access; Actual build/CTest results for this extension — no CI evidence available

### Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`): no concerns
WebSubInterface is a well-structured and comprehensive 3D Slicer extension that implements WebSub messaging, hub management, conferencing, and image display connectivity. The code adheres to Slicer standards (deferred heavy imports, proper cleanup, user-confirmed dependency installation), and packaging rules correctly cover the scripted module and bundled components. No blocking safety or operational issues were found.
Not checked: Live hub integration tests and cloud deployments.

### Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`): needs fixes
I found no malicious or concealed behavior. Dependency installation is confirmed by the user and limited to web-server packages, the hub binds to 127.0.0.1, uploaded zips are validated with path-traversal and file-type checks, and the MIT license is present. The main defect is packaging: Lib/install_spa_zip.py is imported at runtime by HubServer.py but is not listed in the CMake SCRIPTS list, so the 'Download SPA clients' feature fails in an installed build. Secondary concerns are the lack of checksum verification for the downloaded SPA bundle, a cloud hub selected by default that receives user data, and the use of a branch ref as scm_revision. I did not verify the full ImageDisplayClient, the routes, or the build scripts.
Not checked: Full text of ImageDisplayClient.py, ConferenceDialog.py, and the hub routes (oauth.py, admin.py, hub_api.py, bind_ws.py, payloads.py), including authentication and input handling.; hub/scripts/*, deploy-fly.sh, publish-docker.sh and the GitHub workflows, which may publish images and SPA releases.; Licenses and contents of the spa-clients release asset and of the bundled SPA sources (OHIF, SlicerLive, Slim).; Whether the Slicer PyPI packages (fastapi, uvicorn, aiohttp, PyJWT) resolve on the target Slicer versions. No build or install was run.; The upstream source at commit da1a7bae; I relied on the file contents supplied in the prompt and the files I read with the tools.; The CTest offline test scripts and the live smoke tests.
Questions for the author: Is Lib/install_spa_zip.py meant to be installed as a module script? If so, please add it to MODULE_PYTHON_SCRIPTS and confirm that the download path works in an installed build.; Will the spa-clients.zip release asset be published with a checksum that the module can verify?; Should the default hub be the cloud OIDC service, given that study metadata may leave the user's machine? Is there a published privacy or data-retention statement for that service?

