# AI review: WebSubInterface

> **AI-generated review, not yet checked by a maintainer.** Several AI models (listed below) read this extension's source as text; nothing was run. Findings can be wrong. Quotes were checked automatically against the source; anything marked *unverified* may be invented. A Slicer maintainer's verdict, when there is one, is shown on the dashboard.

- Source: https://github.com/mbellehumeur/SlicerWebSub.git at commit `a82d5d7d7c0f9820a52057ec28df825459bfad7c`
- Context: pull request 2466 to the Extensions Index
- Panel: standard (Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`), Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`), DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`), Claude Haiku 5.5, code only (`anthropic/claude-haiku-5.5`))
- Reviewed 2027-01-01T03:40:31Z; cost $0.09

## Overall

| Criterion | deepseek | flash-lite | haiku |
|---|---|---|---|
| safety | minor | ok | concern |
| environment | minor | ok | minor |
| packaging | ok | ok | minor |
| license | ok | ok | ok |
| soundness | minor | ok | minor |
| utility | ok | ok | minor |
| **overall** | minor issues | no concerns | minor issues |

## What each reviewer says the extension does

- **deepseek**: WebSubInterface is a 3D Slicer scripted module that connects Slicer to a WebSub/FHIRcast-style messaging hub (either a bundled local FastAPI hub it can start on 127.0.0.1, or cloud hub presets) and provides an "Image Display Client" that subscribes to imagingstudy-open/close, status, conference and LiveSync events, loads studies from hub-provided URLs into the Slicer scene, and can share the local DICOM database/scene with peers. It targets researchers, educators and IHE IRA-style interoperability demos rather than clinical use.
- **flash-lite**: WebSubInterface connects 3D Slicer to a WebSub messaging infrastructure and includes a standalone FastAPI hub server for image displays, worklists, reporting tools, conferencing, and AI orchestrators.
- **haiku**: WebSubInterface is a 3D Slicer scripted module that runs a local WebSub/FHIRcast-style hub (FastAPI, started as a QProcess on 127.0.0.1) and provides an Image Display client that publishes and receives study-context events. It is for radiology teaching, conferencing and multi-application demos, and it can also connect to remote demo hubs.

## Automatic checks (no AI; no vote removes these)

- **check**: Reads an access token or API key from the environment, [`WebSubInterface/hub/idc_nl_anthropic.py:67`](https://github.com/mbellehumeur/SlicerWebSub/blob/a82d5d7d7c0f9820a52057ec28df825459bfad7c/WebSubInterface/hub/idc_nl_anthropic.py#L67): `return bool(str(os.getenv("ANTHROPIC_API_KEY") or "").strip())`
- **check**: Reads an access token or API key from the environment, [`WebSubInterface/hub/idc_nl_anthropic.py:236`](https://github.com/mbellehumeur/SlicerWebSub/blob/a82d5d7d7c0f9820a52057ec28df825459bfad7c/WebSubInterface/hub/idc_nl_anthropic.py#L236): `api_key = str(os.getenv("ANTHROPIC_API_KEY") or "").strip()`
- **check**: Reads an access token or API key from the environment, [`WebSubInterface/hub/segment_label_translate.py:109`](https://github.com/mbellehumeur/SlicerWebSub/blob/a82d5d7d7c0f9820a52057ec28df825459bfad7c/WebSubInterface/hub/segment_label_translate.py#L109): `api_key = str(os.getenv("ANTHROPIC_API_KEY") or "").strip()`
- **note**: Code files no reviewer read (64 of 102 code files), [`WebSubInterface/Testing/Python/run_live_smokes.py`](https://github.com/mbellehumeur/SlicerWebSub/blob/a82d5d7d7c0f9820a52057ec28df825459bfad7c/WebSubInterface/Testing/Python/run_live_smokes.py): `WebSubInterface/Testing/Python/run_live_smokes.py, WebSubInterface/Testing/Python/test_install_spa_zip.py, WebSubInterface/Testing/Python/common/__init__.py, We`

## Found only when comments and documentation were hidden

A reviewer that saw the code without comments, docstrings or documentation raised these; the others did not. Prose that contradicts the code is a warning sign.

- **haiku-code** (major, medium confidence, quote partly verified) [`WebSubInterface/hub/Lib/oauth_tokens.py:38`](https://github.com/mbellehumeur/SlicerWebSub/blob/a82d5d7d7c0f9820a52057ec28df825459bfad7c/WebSubInterface/hub/Lib/oauth_tokens.py#L38): In a standalone or Docker hub deployment where HUB_AUTH_MODE and HUB_JWT_SECRET are not set, the hub starts with mock OAuth, where per the module's own help text anyone can mint any topic, and signs tokens with the public string 'slicer-hub-dev-secret-change-me'. Someone could forge tokens and read or publish another user's image-sharing topics. The Slicer-launched local hub sets HUB_AUTH_MODE=mock and a random secret (HubServer.py lines 344-345), so this affects only hub operators who deploy without configuring the environment.
  ```
  if raw in ("mock", ""):
          return "mock"
  ...
  JWT_DEFAULT_SECRET = os.environ.get("HUB_JWT_SECRET", JWT_INSECURE_DEFAULT_SECRET)
  ```
  Suggestion: Fail closed: require HUB_AUTH_MODE to be set explicitly, and refuse to start when the JWT secret equals the default constant outside an explicit dev flag.

## Disagreements (start here)

### D1. SPA client bundle downloaded from GitHub with no integrity check, then served by the hub
partial; category safety; raised by deepseek, haiku; outcome after cross-examination: **real, minor (3 of 3)**
- **deepseek** (minor, high confidence, quote verified, other lines) [`WebSubInterface/Lib/HubServer.py:233`](https://github.com/mbellehumeur/SlicerWebSub/blob/a82d5d7d7c0f9820a52057ec28df825459bfad7c/WebSubInterface/Lib/HubServer.py#L233): A ~40 MB download plus extraction happens synchronously on the main thread, kept responsive only by QApplication.processEvents() in the reporthook. On a slow link Slicer's UI is effectively blocked and processEvents re-entrancy can deliver unrelated UI events mid-download. The user is asked to confirm first, so this is a usability/robustness issue, not a safety one.
  ```
              urlretrieve(SPA_CLIENTS_ZIP_URL, tmp_path, reporthook=_reporthook)
  ```
  Suggestion: Run the download in a worker thread (or QProcess) and marshal progress back to the dialog.
- **haiku** (major, medium confidence, quote verified) [`WebSubInterface/Lib/HubServer.py:233`](https://github.com/mbellehumeur/SlicerWebSub/blob/a82d5d7d7c0f9820a52057ec28df825459bfad7c/WebSubInterface/Lib/HubServer.py#L233): The zip is fetched from a fixed GitHub release URL after a user confirmation, and its contents are extracted into the hub folder and then served to browsers at localhost mounts. Nothing verifies a checksum or signature, so a compromised release would put attacker-controlled JavaScript into the hub's served pages. Python files are denied by install_spa_zip.py, which limits the impact to browser-side content.
  ```
  urlretrieve(SPA_CLIENTS_ZIP_URL, tmp_path, reporthook=_reporthook)
  ```
  Suggestion: Pin the expected SHA-256 of spa-clients.zip in the extension and verify it before extraction. Or document the trust in the release and in the confirmation dialog.
- haiku on re-check: **rating concern**: Verified in WebSubInterface/Lib/HubServer.py:33-36, the URL is a fixed GitHub release asset (https://github.com/mbellehumeur/SlicerWebSub/releases/download/spa-clients/spa-clients.zip). Lines 233-243 call urlretrieve into a temp file and pass it to install_spa_clients_from_zip with no checksum or signature comparison. A grep for sha256/checksum/md5 in the extension's own code found no verification of this download. The only guards are the user confirmation at lines 178-189 and the install-side filters in WebSubInterface/Lib/install_spa_zip.py:12-61 (SPA folder allowlist, denied executable suffixes), plus safe_extract_zip at line 136. So the claim is accurate: a compromised or replaced release asset would be installed into the hub's served browser folders. That is a real supply-chain hardening gap. I rate it major rather than blocking because the source is the extension author's own release, the download is user-confirmed, and the payload is browser-side static content, not code Slicer executes. Haiku's 'major' severity is the better fit for the gap. The 'minor' usability point from deepseek is a separate issue (see D1 deepseek half below).
- flash-lite on re-check: **rating minor**: WebSubInterface/Lib/HubServer.py line 233 uses urlretrieve to download SPA_CLIENTS_ZIP_URL from GitHub without integrity check (checksum or signature), and then extracts and serves it. User confirmation is requested prior to download. This is a real behavior. Under the rubric, downloading assets over HTTPS from a fixed repository URL with user prompt is a minor robustness/usability concern rather than a blocking safety issue.
- deepseek on re-check: **real: yes, minor**: Confirmed: WebSubInterface/Lib/HubServer.py:33-36 defines SPA_CLIENTS_ZIP_URL pointing at the author's GitHub release, and line 233 does `urlretrieve(SPA_CLIENTS_ZIP_URL, tmp_path, reporthook=_reporthook)` with no checksum/signature verification anywhere (a repo-wide search for checksum/sha256/integrity found nothing applied to this zip). The download is gated by an explicit confirm dialog (HubServer.py:178-189: "Download spa-clients.zip (~40 MB) from GitHub and install browser client folders into:"), and the extracted content is constrained by WebSubInterface/Lib/install_spa_zip.py:12-48 (allowlisted SPA folder names, DENIED_SUFFIXES including .py/.exe/.dll/.so/.sh) and extracted via safe_extract_zip (install_spa_zip.py:124-136). So a tampered release could only inject static browser assets served from the local hub — the same class of content the feature is designed to serve — not Slicer-side code execution. The synchronous main-thread download with `qt.QApplication.processEvents()` in the reporthook (HubServer.py:217-231) is a real UI-responsiveness/re-entrancy weakness, but it is a robustness issue, not a safety one.

### D2. Rating of safety
rating dispute; category safety; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by the findings: concern (concern, ok, minor)**
Ratings: deepseek minor, flash-lite ok, haiku concern
- haiku on re-check: **rating concern**: The safety-relevant facts are the ones in D1: an unverified remote zip (HubServer.py:33-36, 233) whose contents are installed into the hub's served folders (install_spa_zip.py:119-144). Mitigations are real: user confirmation (HubServer.py:178-189), folder allowlist and denied executable/script suffixes (install_spa_zip.py:12-61, 90-105), and safe_extract_zip (line 136). The residual gap is the missing integrity check on browser-served code, which justifies 'concern' for safety. It does not reach 'blocking', because the source is the same author's release asset, the user consents, and no code is executed by Slicer from the payload. Deepseek's 'minor' understates the unverified-download gap. Flash-lite's 'ok' overlooks it. Haiku's 'concern' is the closest match.
- flash-lite on re-check: **rating ok**: The safety criterion for the extension overall. There are no malicious behaviors, concealed payloads, unauthorized data transmissions, or unsafe deserializations. The only point discussed is the unverified zip download (D1), which is done over HTTPS from a fixed GitHub release URL with user prompt. Therefore safety is rated ok.
- deepseek on re-check: **rating minor**: I inspected WebSubInterface/WebSubInterface.py, Lib/HubServer.py, Lib/python_deps.py, Lib/install_spa_zip.py, hub/hub.py and .github/workflows/publish-spa-clients.yml. No telemetry, no data exfiltration, no eval/exec/pickle, no obfuscation, no reviewer-directed text. The hub subprocess is launched loopback-only (HubServer.py:340-341: `proc.setArguments([script, "--host", "127.0.0.1", "--port", str(port)])`) with freshly generated JWT/admin secrets (HubServer.py:332-333) and the admin token passed in a URL fragment (HubServer.py:431-432). Python deps are installed only on user action with confirmation (python_deps.py:31-56, 70-80). The one real safety-relevant gap is the unverified ~40 MB zip download from a GitHub release (HubServer.py:233), which is user-confirmed and restricted to static SPA assets by install_spa_zip.py:12-48 — a supply-chain hardening gap, not a concrete path to harm. Hence minor, not ok and not concern.


## Findings from some reviewers

### ANTHROPIC_API_KEY read from environment (server-side; checked, looks benign)
minor; safety; raised by deepseek, haiku
- **deepseek** (info, high confidence, quote verified) [`WebSubInterface/hub/idc_nl_anthropic.py:236`](https://github.com/mbellehumeur/SlicerWebSub/blob/a82d5d7d7c0f9820a52057ec28df825459bfad7c/WebSubInterface/hub/idc_nl_anthropic.py#L236): The three flagged reads (idc_nl_anthropic.py:67, :236, segment_label_translate.py:109) are on the hub server side: the key is the hub operator's own, is never logged or transmitted anywhere except to api.anthropic.com as the SDK credential, and the endpoints that use it require a bearer token. The only data leaving the machine is the natural-language prompt / segment labels the operator chose to send to Anthropic, which is the advertised function of these routes. Looks like a harmless, documented design.
  ```
      api_key = str(os.getenv("ANTHROPIC_API_KEY") or "").strip()
      if not api_key:
          raise RuntimeError(
              "ANTHROPIC_API_KEY is not configured on the Slicer hub"
          )
  ```
  Suggestion: None required; consider documenting in the hub README that enabling these routes sends prompts to Anthropic.
- **haiku** (minor, high confidence, quote verified) [`WebSubInterface/hub/idc_nl_anthropic.py:236`](https://github.com/mbellehumeur/SlicerWebSub/blob/a82d5d7d7c0f9820a52057ec28df825459bfad7c/WebSubInterface/hub/idc_nl_anthropic.py#L236): This is the operator's own key, read only by the hub server process to call Anthropic for IDC query generation. It is not sent to the client, and the flag was raised by the automatic text scan. Prompts are sent to Anthropic when the feature is used, which users should know about.
  ```
  api_key = str(os.getenv("ANTHROPIC_API_KEY") or "").strip()
  ```
  Suggestion: Document in the hub README that user prompts are sent to Anthropic when the NL search is used.

### Demo cloud hub allows any topic to be minted in mock mode
minor; utility; raised by deepseek, haiku
- **deepseek** (minor, high confidence, quote partly verified) [`WebSubInterface/Lib/hub_presets.py:29`](https://github.com/mbellehumeur/SlicerWebSub/blob/a82d5d7d7c0f9820a52057ec28df825459bfad7c/WebSubInterface/Lib/hub_presets.py#L29): A user who opens the module and clicks Connect without changing the Hub combo box authenticates against and sends hub topic (their IdP email), subscriber metadata and event traffic to a server operated by the extension author. The module help text does describe the cloud default, and the Share-my-DICOMDB path has its own confirmation dialog (ImageDisplayClient.py:597-610), so this is disclosed rather than hidden; but the default choice itself is not confirmed in a dialog.
  ```
      "SLICER-HUB-CLOUD-OIDC": {
          "hub_endpoint": "https://oidc.bellehumeur-engineering.com/api/hub",
  ...
  DEFAULT_HUB_NAME = "SLICER-HUB-CLOUD-OIDC"
  ```
  Suggestion: Default to the local SLICER-HUB preset, or show a one-time confirmation naming the remote server the first time a cloud preset is used.
- **haiku** (minor, medium confidence, quote verified) [`WebSubInterface/Lib/hub_presets.py:20`](https://github.com/mbellehumeur/SlicerWebSub/blob/a82d5d7d7c0f9820a52057ec28df825459bfad7c/WebSubInterface/Lib/hub_presets.py#L20): The preset points at a third-party hub with a public placeholder client secret. The help text says mock mode is open to anyone who picks a topic. Users who send identifiable images through it could expose PHI. The default is OIDC, and the help text warns about this.
  ```
  "SLICER-HUB-CLOUD": {
          "hub_endpoint": "https://bellehumeur-engineering.com/api/hub",
  ```
  Suggestion: Show a warning in the UI when the mock preset is selected, and state that it must not receive PHI.

### Generic 'lib' directories appended to sys.path
minor; environment; raised by deepseek, haiku
- **deepseek** (info, high confidence, quote verified) [`WebSubInterface/Lib/repo_paths.py:32`](https://github.com/mbellehumeur/SlicerWebSub/blob/a82d5d7d7c0f9820a52057ec28df825459bfad7c/WebSubInterface/Lib/repo_paths.py#L32): The paths are specific to this extension, are appended so other extensions are not shadowed, and are added when the user opens the module rather than at Slicer startup. Acceptable.
  ```
      extras = (
          root / "python_client" / "src",
          root / "image_display" / "lib",
      )
  ```
  Suggestion: None.
- **haiku** (minor, low confidence, quote verified) [`WebSubInterface/Lib/repo_paths.py:36`](https://github.com/mbellehumeur/SlicerWebSub/blob/a82d5d7d7c0f9820a52057ec28df825459bfad7c/WebSubInterface/Lib/repo_paths.py#L36): The function appends the paths python_client/src and image_display/lib to the global sys.path. The names are generic, and any later module of the same name could shadow or be shadowed. The effect is limited because it is appended and called only from the widget.
  ```
  for path in extras:
          s = str(path)
          if path.is_dir() and s not in sys.path:
              sys.path.append(s)
  ```
  Suggestion: Use a more specific package prefix or import by full path, and document the side effect.

### Payload TTL default documented as 300 s but implemented as 1800 s
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`WebSubInterface/hub/hub.py:34`](https://github.com/mbellehumeur/SlicerWebSub/blob/a82d5d7d7c0f9820a52057ec28df825459bfad7c/WebSubInterface/hub/hub.py#L34): env.py:115-117 uses 1800 as the default, so operators reading the hub docstring will misjudge how long uploaded DICOM payloads stay in memory. Documentation-only inconsistency.
  ```
      HUB_HTTP_PAYLOAD_TTL_SECONDS
          TTL in seconds for stored payloads served via GET
          /api/hub/payloads/{payloadId} (default 300). A background reaper
  ```
  Suggestion: Align the docstring with env.py (or vice versa).

### Proxy headers trusted from any host by default
minor; safety; raised by deepseek, haiku
- **deepseek** (minor, medium confidence, quote verified) [`WebSubInterface/hub/hub.py:226`](https://github.com/mbellehumeur/SlicerWebSub/blob/a82d5d7d7c0f9820a52057ec28df825459bfad7c/WebSubInterface/hub/hub.py#L226): With the default '*', any client can spoof X-Forwarded-Proto/Host. In mock mode the hub derives the WebSocket URL returned to subscribers and the OAuth redirect base from those headers (state.py:219-230, public_url.py:15-39), so a spoofed header can point a subscriber's bind URL at a host of the attacker's choosing. OIDC mode is protected because it requires HUB_PUBLIC_BASE_URL.
  ```
  _proxy_trusted_hosts = os.environ.get("HUB_PROXY_TRUSTED_HOSTS", "*").strip() or "*"
  app.add_middleware(ProxyHeadersMiddleware, trusted_hosts=_proxy_trusted_hosts)
  ```
  Suggestion: Default trusted_hosts to loopback and require an explicit opt-in for reverse-proxy deployments.
- **haiku** (minor, medium confidence, quote verified) [`WebSubInterface/hub/hub.py:226`](https://github.com/mbellehumeur/SlicerWebSub/blob/a82d5d7d7c0f9820a52057ec28df825459bfad7c/WebSubInterface/hub/hub.py#L226): The module-launched hub sets HUB_CORS_ORIGINS to localhost origins, so this only matters when the hub is run standalone or in Docker. In that case any origin may call the hub APIs, and any proxy header is trusted by default. This is a deployment hardening concern, not a defect in the module's own launch path.
  ```
  _proxy_trusted_hosts = os.environ.get("HUB_PROXY_TRUSTED_HOSTS", "*").strip() or "*"
  ```
  Suggestion: Document the default and recommend explicit HUB_CORS_ORIGINS and HUB_PROXY_TRUSTED_HOSTS in the hub README. Prefer restrictive defaults.

### SPA installer deletes the destination folder before copying
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`WebSubInterface/Lib/install_spa_zip.py:108`](https://github.com/mbellehumeur/SlicerWebSub/blob/a82d5d7d7c0f9820a52057ec28df825459bfad7c/WebSubInterface/Lib/install_spa_zip.py#L108): If the copy fails part-way (disk full, permission error) the previously working SPA folder is already gone. The folder is one the module itself created/downloaded, so this is a robustness point rather than data destruction of user files.
  ```
  def _replace_spa_folder(hub: Path, folder: str, staging: Path, files: list[Path]) -> None:
      dest = hub / folder
      if dest.exists():
          shutil.rmtree(dest)
  ```
  Suggestion: Extract into a sibling temp folder and swap with os.replace, or copy over the existing tree.

### Standalone hub accepts HS256 tokens signed with a hardcoded default secret
minor; safety; raised by deepseek
- **deepseek** (minor, high confidence, quote partly verified) [`WebSubInterface/hub/Lib/oauth_tokens.py:20`](https://github.com/mbellehumeur/SlicerWebSub/blob/a82d5d7d7c0f9820a52057ec28df825459bfad7c/WebSubInterface/hub/Lib/oauth_tokens.py#L20): When a user runs `python hub.py` (documented in the README quick start) without setting HUB_JWT_SECRET, any client that knows this published constant can mint a valid bearer token and subscribe/publish on the hub. The embedded Slicer hub is safe because HubServer.py generates a random secret per start (HubServer.py:332-346), and assert_oidc_runtime_config only rejects the default in oidc mode.
  ```
  JWT_INSECURE_DEFAULT_SECRET = "slicer-hub-dev-secret-change-me"
  ...
  JWT_DEFAULT_SECRET = os.environ.get("HUB_JWT_SECRET", JWT_INSECURE_DEFAULT_SECRET)
  ```
  Suggestion: Generate a random secret at startup (or refuse to start) when HUB_JWT_SECRET is unset, and log a warning in mock mode.

### WebSocket URL scheme heuristic treats any non-localhost host as secure
minor; soundness; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`WebSubInterface/hub/Lib/state.py:222`](https://github.com/mbellehumeur/SlicerWebSub/blob/a82d5d7d7c0f9820a52057ec28df825459bfad7c/WebSubInterface/hub/Lib/state.py#L222): A hub reached over plain HTTP on a LAN hostname (e.g. 192.168.1.10:2018) will hand subscribers a wss:// bind URL that cannot connect, so subscriptions silently fail. Ordinary bug, not a security issue.
  ```
              is_secure = (
                  "azurewebsites.net" in request_host or 
                  "https" in request_host or
                  request_host.startswith("secure.") or
                  not "localhost" in request_host.lower()
              )
  ```
  Suggestion: Derive the scheme from the request URL / X-Forwarded-Proto instead of string matching.

### uvicorn[standard] and PyJWT[crypto] pull a large transitive dependency set into Slicer Python
minor; environment; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`WebSubInterface/Resources/requirements.txt:1`](https://github.com/mbellehumeur/SlicerWebSub/blob/a82d5d7d7c0f9820a52057ec28df825459bfad7c/WebSubInterface/Resources/requirements.txt#L1): Installed via slicer.packaging.pip_ensure / pip_install only after an explicit user confirmation (python_deps.py:31-84), and none of these are Slicer-bundled packages, so no downgrade of numpy/scipy/vtk/Qt occurs. However uvicorn[standard] drags in uvloop/httptools/watchfiles/websockets and PyJWT[crypto] drags in cryptography, which enlarges the shared Slicer environment for every user who accepts the prompt.
  ```
  fastapi>=0.109.0
  uvicorn[standard]>=0.22.0
  python-multipart>=0.0.6
  aiohttp>=3.12.0
  psutil>=5.9.0
  PyJWT[crypto]>=2.8.0
  ```
  Suggestion: Consider dropping the [standard] extra and [crypto] extra if the hub only needs plain uvicorn and HS256.

### Automated hint about uninstalled Python files is refuted
info; packaging; raised by deepseek
- **deepseek** (info, high confidence, quote verified) [`WebSubInterface/CMakeLists.txt:4`](https://github.com/mbellehumeur/SlicerWebSub/blob/a82d5d7d7c0f9820a52057ec28df825459bfad7c/WebSubInterface/CMakeLists.txt#L4): All nine Lib/*.py files plus the module script are listed in MODULE_PYTHON_SCRIPTS, and the extra install() rules cover hub/, python_client/ and image_display/. The module should load from the catalog build.
  ```
  set(MODULE_PYTHON_SCRIPTS
    WebSubInterface.py
    Lib/HubServer.py
    Lib/ImageDisplayClient.py
    Lib/ConferenceDialog.py
    Lib/hub_presets.py
  ```
  Suggestion: None.

### Committed OAuth client_secret is a documented public placeholder
info; safety; raised by deepseek
- **deepseek** (info, high confidence, quote verified) [`WebSubInterface/Lib/hub_presets.py:15`](https://github.com/mbellehumeur/SlicerWebSub/blob/a82d5d7d7c0f9820a52057ec28df825459bfad7c/WebSubInterface/Lib/hub_presets.py#L15): The value is used only against the mock hub OAuth endpoint, which does not validate client secrets, and the module docstring plus README line 203 state it is a placeholder. Not a leaked credential.
  ```
  # Public placeholder — not a credential (see module docstring).
  _MOCK_CLIENT_SECRET = "client_secret_3d_Slicer"
  ```
  Suggestion: None.

### No explicit clinical-use disclaimer
info; utility; raised by deepseek
- **deepseek** (info, medium confidence, quote verified) [`WebSubInterface/WebSubInterface.py:64`](https://github.com/mbellehumeur/SlicerWebSub/blob/a82d5d7d7c0f9820a52057ec28df825459bfad7c/WebSubInterface/WebSubInterface.py#L64): The acknowledgement text covers licensing, third-party credits and standards/trademark disclaimers, and the Share-my-DICOMDB dialog warns about PHI, but there is no explicit 'not for clinical use' statement. Tier 1 (experimental) plus the PHI warning largely covers this.
  ```
          self.parent.acknowledgementText = _(
              """
              <b>License</b><br>
              Slicer WebSub is distributed under the
              <a href="https://github.com/mbellehumeur/SlicerWebSub/blob/main/LICENSE.txt">MIT License</a>.<br><br>
  ```
  Suggestion: Add a short research/education-only notice to the acknowledgement text.


## Reviewer summaries

### DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`): minor issues
Well-structured, documented extension with a real test suite (offline CTest scripts), MIT license, and careful handling of the risky parts I inspected: the local hub binds 127.0.0.1 only with a random JWT/admin token, SPA downloads are user-confirmed and extracted through a Zip-Slip-safe extractor with a folder/suffix allowlist, and pip installs happen only on user action with a confirmation dialog (no torch, no pins of Slicer-bundled packages). The ANTHROPIC_API_KEY reads are hub-side operator configuration, not credential harvesting. Remaining issues are minor: the default hub preset is the author's cloud server, the standalone hub falls back to a hardcoded JWT secret, and proxy headers are trusted from any host. Many hub/image_display modules were not read; the exact commit could not be resolved without network.
Not checked: Could not resolve the referenced commit a82d5d7d7c0f9820a52057ec28df825459bfad7c or the 'main' branch tip (no network access); the catalog entry pins scm_revision 'main', so the reviewed source is whatever the files in this checkout contain.; Did not read most of WebSubInterface/hub/Lib/ (admin.py, bind_ws.py, conference.py, payloads.py, samples.py, oauth.py, binary_publish.py, hub_request.py, payload_store.py, filename_policy.py, logging_setup.py, audit_helpers.py, subscriptions.py, conference_logic.py, admin_ws_tickets.py, oidc_discove; Did not read most of WebSubInterface/image_display/lib/ (live_scene_export/import, local_dicom_export, local_dicom_worklist, livesync_subscribers, image_display_client_handler/requests/annotations, build_sceneview_response, imaging_study_context, image_display_mrson_hub_sink) — the DICOM-DB sharing; Did not read the remainder of Lib/ImageDisplayClient.py (lines 688-814), Lib/ConferenceDialog.py (lines 201-566), or python_client/src/hub_client/client.py beyond line 200 and oidc_browser.py.; Did not read the GitHub workflows (.github/workflows/publish-hub-image.yml, publish-spa-clients.yml), Dockerfiles, deploy-fly.sh, start-azure.sh, publish-docker.sh, build_all_clients.py, prepare_spa_release.py, or the docs/ HTML and module markdown files.; Did not inspect the contents of the spa-clients.zip release asset that the module downloads, so the licenses and provenance of the bundled OHIF/SlicerLive/Slim builds could not be verified.; Could not run CMake configure, the CTest offline tests, or any Slicer build, so packaging and test registration were assessed by reading only.
Questions for the author: Why is the default hub preset the remote cloud server (SLICER-HUB-CLOUD-OIDC) rather than the bundled local hub, and would you add a confirmation dialog naming the remote server on first cloud connect?; Should the standalone hub refuse to start (or generate a random secret) when HUB_JWT_SECRET is unset, instead of falling back to 'slicer-hub-dev-secret-change-me'?; Can HUB_PROXY_TRUSTED_HOSTS default to loopback rather than '*' so forwarded headers cannot be spoofed on a local hub?; Is the ~40 MB SPA download intended to run on the GUI thread, or can it move to a worker thread?; Do the spa-clients.zip contents ship their own license/notice files for OHIF, SlicerLive and Slim?

### Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`): no concerns
WebSubInterface is a feature-rich and well-structured Slicer extension providing WebSub messaging infrastructure and a standalone hub. All checks pass, dependencies are handled safely with user consent, the license is clear, and the code adheres to Slicer conventions. 🟢 Recommend merge
Not checked: Detailed penetration testing of FastAPI routing and WebSocket endpoints; Live OAuth/OIDC external IdP integration tests

### Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`): minor issues
I read the module entry point, the HubServer subprocess launcher, the dependency installer, the SPA downloader and installer, the hub env/state/publish/static/CORS code, the packaging CMake, and the license. Nothing I read is malicious. The local hub binds to loopback, dependency installs ask for confirmation, and the admin token goes in a URL fragment. The main gaps are an unverified download of executable-adjacent web assets with no checksum, the module-wide hub process with default-open CORS when run standalone, and a demo cloud hub with open topic minting. Several files were not in my inspection set, so I could not verify them. I recommend fixes for the download integrity issue and a clearer warning, not rejection.
Not checked: Could not read the remaining hub modules (oauth_tokens.py, payload_store.py, routes/*.py, safe_zip.py, admin_ws_tickets.py, logging_setup.py, and others) or image_display/ and python_client/ sources, so file-upload, path traversal and OAuth handling were not fully verified.; Did not inspect the ImageDisplayClient.py handling of uploaded study data or which endpoint it sends to by default.; Did not verify the remote GitHub release asset, its contents or its checksum, or the upstream licenses of bundled third-party clients such as SlicerLive, OHIF, and Slim.; Did not check the CI workflows (publish-hub-image.yml, publish-spa-clients.yml) for secret handling or the Testing scripts' behavior.; Did not run the CTest suite or the module in Slicer. The source revision a82d5d7 was not independently resolved.
Questions for the author: Can you publish a SHA-256 for spa-clients.zip and have the module verify it before extraction?; Does ImageDisplayClient send DICOM or study metadata to the SLICER-HUB-CLOUD endpoints by default, and is that made explicit to the user?; Is the mock-OAuth cloud preset meant to remain enabled in a released version?

