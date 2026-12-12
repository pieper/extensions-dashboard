# AI review: TOMAAT

> **AI-generated review, not yet checked by a maintainer.** Several AI models (listed below) read this extension's source as text; nothing was run. Findings can be wrong. Quotes were checked automatically against the source; anything marked *unverified* may be invented. A Slicer maintainer's verdict, when there is one, is shown on the dashboard.

- Source: https://github.com/faustomilletari/TOMAAT-Slicer.git at commit `80cf25c2f985c38c81ad6c7aaa5b252954604d12`
- Context: Extensions Index catalog entry
- Panel: triage (Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`), Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`), DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`))
- Reviewed 2026-12-07T00:46:20Z; cost $0.06

## Overall

| Criterion | deepseek | flash-lite | haiku |
|---|---|---|---|
| safety | concern | ok | concern |
| environment | blocking | minor | concern |
| packaging | minor | ok | ok |
| license | ok | ok | concern |
| soundness | concern | ok | concern |
| utility | minor | ok | minor |
| **overall** | needs fixes | minor issues | needs fixes |

## What each reviewer says the extension does

- **deepseek**: TOMAAT lets a Slicer user send a selected volume, fiducials or transform to a remote deep-learning inference service (either a user-entered URL or one listed by a public discovery server) and loads the returned label map, mesh, fiducials or transform back into the scene. It is aimed at researchers experimenting with cloud-based segmentation, not clinical use.
- **flash-lite**: TOMAAT is a 3D Slicer extension that provides access to deep learning based volumetric analysis and segmentation services hosted in the cloud.
- **haiku**: TOMAAT is a Slicer scripted module that uploads a user-selected volume, fiducials, transforms and parameters to a remote TOMAAT inference server and loads the returned label maps, meshes, fiducials and transforms back into the scene. It targets researchers who want cloud deep-learning segmentation inside Slicer.

## Disagreements (start here)

### D1. Fiducial responses use an API removed in Slicer 5 and leak the temp file
single; category soundness; raised by deepseek; outcome after cross-examination: **not re-checked**
- **deepseek** (major, high confidence, quote partly verified) [`TOMAAT/TOMAAT.py:548`](https://github.com/faustomilletari/TOMAAT-Slicer/blob/80cf25c2f985c38c81ad6c7aaa5b252954604d12/TOMAAT/TOMAAT.py#L548): `slicer.util.loadMarkupsFiducialList` no longer exists in Slicer 5 (replaced by loadMarkups), so any server returning a 'Fiducials' response raises AttributeError and the result is lost; the exception is swallowed by the generic handler in onApplyButton. The temp .fcsv is also never removed, unlike the other receive_* methods.
  ```
  with open(tmp_fiducials_fcsv, 'wb') as f:
              f.write(prefix.encode("utf-8"))
              for i,row in enumerate(data['content'].split(";")):
                  x,y,z = row.split(",")
                  f.write("\n{},{},{},{},0,0,0,1,1,1,0,{},{},".format("Fid-ID"+str(i),x,y,z,"Fid-"+str(i+1)).encode("utf-8"))
  
  ```
  Suggestion: Use slicer.util.loadMarkups (with a version check) and delete the temporary file in a finally block.

### D2. Server-controlled label used unsanitised in a file path (write outside temp dir)
partial; category safety; raised by deepseek, haiku; outcome after cross-examination: **not re-checked**
- **deepseek** (major, high confidence, quote verified) [`TOMAAT/TOMAAT.py:491`](https://github.com/faustomilletari/TOMAAT-Slicer/blob/80cf25c2f985c38c81ad6c7aaa5b252954604d12/TOMAAT/TOMAAT.py#L491): `data['label']` comes from the remote server's JSON response. A malicious or compromised service (reachable via the public discovery list, or a MITM on the plain-HTTP discovery channel) can return a label such as '../../../../home/user/.config/...' so the base64 payload is written to an arbitrary directory outside the temp folder, with an attacker-chosen name suffix. The file is then loaded as a label volume, so the write is not even visible to the user.
  ```
  tmp_segmentation_mha = os.path.join(self.savepath, data['label']+'_result' + '.mha')
          with open(tmp_segmentation_mha, 'wb') as f:
              f.write(__base64_decode__( data['content'] ))
  ```
  Suggestion: Generate the filename locally (e.g. uuid4) and never incorporate server-supplied strings into paths; validate that the resolved path stays inside savepath.
- **haiku** (major, high confidence, quote verified) [`TOMAAT/TOMAAT.py:491`](https://github.com/faustomilletari/TOMAAT-Slicer/blob/80cf25c2f985c38c81ad6c7aaa5b252954604d12/TOMAAT/TOMAAT.py#L491): receive_label_volume builds the output path from a field of the server response. If 'label' contains path separators or is absolute, os.path.join discards savepath, so the base64 payload is written to an arbitrary path the user can write to. The file is then loaded and removed. A malicious or compromised service, or a MITM that gets past the fingerprint check, can overwrite user files. The user only needs to select or connect to that service.
  ```
  tmp_segmentation_mha = os.path.join(self.savepath, data['label']+'_result' + '.mha')
  with open(tmp_segmentation_mha, 'wb') as f:
      f.write(__base64_decode__( data['content'] ))
  ```
  Suggestion: Ignore the server's label string for the path. Use a uuid-based filename in savepath, or validate that os.path.basename(label) == label and reject anything else.

### D3. Rating of safety
rating dispute; category safety; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by majority: concern (2 of 3)**
Ratings: deepseek concern, flash-lite ok, haiku concern

### D4. Rating of environment
rating dispute; category environment; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by the findings: concern (blocking, minor, concern)**
Ratings: deepseek blocking, flash-lite minor, haiku concern

### D5. Rating of license
rating dispute; category license; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by majority: ok (2 of 3)**
Ratings: deepseek ok, flash-lite ok, haiku concern

### D6. Rating of soundness
rating dispute; category soundness; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by majority: concern (2 of 3)**
Ratings: deepseek concern, flash-lite ok, haiku concern


## Findings all reviewers agree on

### pip installs run at module import, modifying Slicer's shared Python environment
blocking; environment; raised by deepseek, flash-lite, haiku
- **deepseek** (blocking, high confidence, quote verified) [`TOMAAT/utils/dependencies.py:15`](https://github.com/faustomilletari/TOMAAT-Slicer/blob/80cf25c2f985c38c81ad6c7aaa5b252954604d12/TOMAAT/utils/dependencies.py#L15): TOMAAT.py line 1 does `from utils import dependencies as tomaatdependencies`, so this file executes whenever Slicer imports the scripted module (i.e. at startup for every user who installed the extension). If requests_toolbelt or pyOpenSSL are missing it silently runs slicer.util.pip_install('requests_toolbelt') / pip_install('pyOpenSSL') into Slicer's bundled Python, with no user confirmation and even for users who never open the module. pyOpenSSL pulls cryptography, which can conflict with the version Slicer bundles, breaking other extensions.
  ```
  # install requests
  try:
    import requests
  except:
    pip_install('requests')
  ```
  Suggestion: Remove the import-time installs; import requests_toolbelt/pyOpenSSL lazily inside the functions that need them and, if missing, ask the user before installing (or declare the dependency in the extension metadata).
- **flash-lite** (major, high confidence, quote verified) [`TOMAAT/utils/dependencies.py:31`](https://github.com/faustomilletari/TOMAAT-Slicer/blob/80cf25c2f985c38c81ad6c7aaa5b252954604d12/TOMAAT/utils/dependencies.py#L31): The extension automatically runs pip install at module import time (`import utils.dependencies` in `TOMAAT.py`) to install third-party python packages (`requests`, `requests_toolbelt`, `pyOpenSSL`) if they are missing. In 3D Slicer extensions, package installation should be handled via CMake / `build_dependencies` or requested explicitly with user confirmation rather than silently installing packages at import time.
  ```
  # install OpenSSL
  try:
    import OpenSSL
  except:
    pip_install('pyOpenSSL')
    import OpenSSL
  ```
  Suggestion: Declare required packages in the extension's build dependencies or handle installation with user consent rather than at module import time.
- **haiku** (major, high confidence, quote verified, other lines) [`TOMAAT/utils/dependencies.py:5`](https://github.com/faustomilletari/TOMAAT-Slicer/blob/80cf25c2f985c38c81ad6c7aaa5b252954604d12/TOMAAT/utils/dependencies.py#L5): dependencies.py installs packages at import, with no version pins and no user confirmation. TOMAAT.py imports it at top level, so the install can run as soon as Slicer loads the module, which affects users who never open TOMAAT. Installing pyOpenSSL can also pull or upgrade cryptography, which may conflict with packages Slicer already bundles.
  ```
  try:
    import OpenSSL
  except:
    pip_install('pyOpenSSL')
    import OpenSSL
  ```
  Suggestion: Move imports into the functions that need them. Ask the user before installing, use slicer.util.pip_install on demand with a tested version, and replace bare except clauses so real errors are not hidden.


## Findings from some reviewers

### Class-level message dict is never reset, so stale data is re-sent
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`TOMAAT/TOMAAT.py:398`](https://github.com/faustomilletari/TOMAAT-Slicer/blob/80cf25c2f985c38c81ad6c7aaa5b252954604d12/TOMAAT/TOMAAT.py#L398): `message` and `list_files_cleanup` are class attributes shared by every TOMAATLogic instance and are never cleared between runs. Fields from a previous request (e.g. a volume sent to a different destination key) remain in the multipart body of later requests, so data the user did not select in the current session can be uploaded to a different server.
  ```
  class TOMAATLogic(ScriptedLoadableModuleLogic):
      message = {}
      savepath = tempfile.gettempdir()
      node_name = None
  ```
  Suggestion: Initialise self.message = {} and self.list_files_cleanup = [] in __init__ (or at the start of run()).

### Delayed responses are polled only once
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`TOMAAT/TOMAAT.py:585`](https://github.com/faustomilletari/TOMAAT-Slicer/blob/80cf25c2f985c38c81ad6c7aaa5b252954604d12/TOMAAT/TOMAAT.py#L585): A 'DelayedResponse' is polled exactly once, one second later. If the remote job is not finished, the user silently gets no result and no indication that processing is still pending; exceptions inside the timer callback are also unhandled.
  ```
  def check_response():
              print('TRYING TO OBTAIN DELAYED RESPONSE')
              reply = SSLUtil.post(delayed_url, data={'request_id': data['request_id']}, timeout=5.0)
              responses_json = reply.json()
              self.process_responses(responses_json, server_url)
  
  ```
  Suggestion: Poll with a bounded retry/backoff loop, show progress, and report timeout to the user.

### Fingerprint store written into the extension installation directory
minor; safety; raised by deepseek, haiku
- **deepseek** (minor, high confidence, quote verified) [`TOMAAT/TOMAAT.py:402`](https://github.com/faustomilletari/TOMAAT-Slicer/blob/80cf25c2f985c38c81ad6c7aaa5b252954604d12/TOMAAT/TOMAAT.py#L402): Trusted-host fingerprints are persisted next to the module source (writeFingerprintFile, TOMAAT.py:710-716). On system-wide or read-only installs (Program Files, root-owned extension folders) the write raises an uncaught exception after the user has already approved the host, and it modifies files owned by the installation rather than user settings.
  ```
  fingerprint_file = os.path.join(os.path.dirname(__file__), "known_hosts.json")
      if os.path.exists(fingerprint_file):
          SSLUtil.loadFingerprintsFromFile(fingerprint_file)
  ```
  Suggestion: Store the fingerprint file in a per-user Slicer settings directory (e.g. slicer.app.userSettings() or QStandardPaths) and handle write failures gracefully.
- **haiku** (minor, high confidence, quote verified) [`TOMAAT/TOMAAT.py:399`](https://github.com/faustomilletari/TOMAAT-Slicer/blob/80cf25c2f985c38c81ad6c7aaa5b252954604d12/TOMAAT/TOMAAT.py#L399): message and list_files_cleanup are class attributes, so they persist across runs and can resend stale fields. cleanup() runs only from process_responses. If SSLUtil.post raises inside run(), the patient-image .mha files written to the system temp directory are never removed.
  ```
  message = {}
      savepath = tempfile.gettempdir()
      node_name = None
  ```
  Suggestion: Initialize message and list_files_cleanup per run in __init__. Wrap run() in try/finally so temp files are removed, and consider a private temp directory.

### Generic top-level package name 'utils' added to Slicer's sys.path
minor; environment; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`TOMAAT/TOMAAT.py:1`](https://github.com/faustomilletari/TOMAAT-Slicer/blob/80cf25c2f985c38c81ad6c7aaa5b252954604d12/TOMAAT/TOMAAT.py#L1): Slicer adds each scripted module's directory to sys.path, so this creates a top-level package named `utils` that can shadow, or be shadowed by, another extension's `utils` package, causing import errors or executing the wrong module's code.
  ```
  from utils import dependencies as tomaatdependencies
  ```
  Suggestion: Rename the package to something unique (e.g. TOMAATUtils) or use relative imports within a uniquely named package.

### KeyError when the selected transform is a generic vtkMRMLTransformNode
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`TOMAAT/TOMAAT.py:456`](https://github.com/faustomilletari/TOMAAT-Slicer/blob/80cf25c2f985c38c81ad6c7aaa5b252954604d12/TOMAAT/TOMAAT.py#L456): TransformWidget accepts 'vtkMRMLTransformNode' (utils/ui.py:114), but only the three subclasses set transformType; for any other transform node transformType stays '' and dtype[''] raises KeyError, aborting the whole request with the generic 'Error during remote processing' message.
  ```
  transformType = ""
          if isinstance(selected_node, slicer.vtkMRMLGridTransformNode):
              transformType = "grid"
          elif isinstance(selected_node, slicer.vtkMRMLBSplineTransformNode):
              transformType = "bspline"
          elif isinstance(selected_node, slicer.vtkMRMLLinearTransformNode):
  ```
  Suggestion: Reject unsupported transform types with a clear message before saving, or derive the type from the node class name.

### README says there is no encryption, but the code enforces HTTPS
minor; soundness; raised by haiku
- **haiku** (minor, high confidence, quote verified) [`README.md:7`](https://github.com/faustomilletari/TOMAAT-Slicer/blob/80cf25c2f985c38c81ad6c7aaa5b252954604d12/README.md#L7): README.md line 6 says data is sent 'without any encription', while verifyConnectionToServer rejects non-https URLs (TOMAAT.py line 677). Users reading the README get an inaccurate picture of transport security.
  ```
  by sending your data over the network to remote hosts without any encription.
  ```
  Suggestion: Describe the actual transport: HTTPS with certificate pinning and the trust-on-first-use fallback, and the remaining risks.

### README use restriction conflicts with GPL-3.0
minor; license; raised by deepseek, haiku
- **deepseek** (info, high confidence, quote verified) [`README.md:6`](https://github.com/faustomilletari/TOMAAT-Slicer/blob/80cf25c2f985c38c81ad6c7aaa5b252954604d12/README.md#L6): The repository is GPL-3.0 (LICENSE), which grants unrestricted use, so this README sentence is a conflicting additional term. It does not restrict distribution, so it is not a distribution-permission blocker, but it should be reconciled with the license text.
  ```
  Any use of this software for finalities other than "having fun with it" is prohibited.
  ```
  Suggestion: Reword the disclaimer as a research-use warning rather than a prohibition, or state it as an additional term under GPL-3.0 section 7.
- **haiku** (minor, medium confidence, quote verified) [`README.md:6`](https://github.com/faustomilletari/TOMAAT-Slicer/blob/80cf25c2f985c38c81ad6c7aaa5b252954604d12/README.md#L6): The README says any use other than 'having fun' is prohibited. GPL-3.0 section 10 forbids further restrictions on the rights granted. LICENSE is unmodified GPL-3.0, so the project's stated terms are inconsistent. Clarify the terms before distribution.
  ```
  Any use of this software for finalities other than "having fun with it" is prohibited.
  ```
  Suggestion: Reword as a non-binding research-only advisory consistent with GPL-3.0, and keep the medical-use disclaimer.

### Received transform filename depends on self.node_name, which may be None
minor; soundness; raised by deepseek, haiku
- **deepseek** (minor, medium confidence, quote verified) [`TOMAAT/TOMAAT.py:565`](https://github.com/faustomilletari/TOMAAT-Slicer/blob/80cf25c2f985c38c81ad6c7aaa5b252954604d12/TOMAAT/TOMAAT.py#L565): node_name is only set when a volume or transform was uploaded (TOMAAT.py:414, 467). If a server returns a Transform* response for a request that contained only fiducials/sliders, node_name is None and the concatenation raises TypeError; the user's node name is also used verbatim in a path, so names containing '/' write into subdirectories.
  ```
  tmp_transform = os.path.join(self.savepath, self.node_name + '_result' + dtype[transformType])
          with open(tmp_transform, 'wb') as f:
              f.write(__base64_decode__( data['content'] ))
  ```
  Suggestion: Use a uuid-based temporary filename and rename/annotate the loaded node afterwards.
- **haiku** (minor, medium confidence, quote verified) [`TOMAAT/TOMAAT.py:565`](https://github.com/faustomilletari/TOMAAT-Slicer/blob/80cf25c2f985c38c81ad6c7aaa5b252954604d12/TOMAAT/TOMAAT.py#L565): receive_transform builds the output name from self.node_name, which is set only when a local transform is sent and may be None. The concatenation then raises TypeError, and the name is unrelated to the response.
  ```
  tmp_transform = os.path.join(self.savepath, self.node_name + '_result' + dtype[transformType])
  ```
  Suggestion: Use a uuid filename and handle the missing-name case explicitly.

### Selection handler raises IndexError when nothing is selected
minor; soundness; raised by haiku
- **haiku** (minor, high confidence, quote verified) [`TOMAAT/TOMAAT.py:232`](https://github.com/faustomilletari/TOMAAT-Slicer/blob/80cf25c2f985c38c81ad6c7aaa5b252954604d12/TOMAAT/TOMAAT.py#L232): itemSelectionChanged fires when the selection is cleared. item[0] then raises an uncaught IndexError in the Qt slot and prints a traceback.
  ```
  item = self.serviceTree.selectedItems()
          item = item[0]
  ```
  Suggestion: Return early when the selection list is empty.

### Service discovery over plain HTTP can inject arbitrary service endpoints
minor; safety; raised by deepseek, haiku
- **deepseek** (minor, medium confidence, quote verified) [`TOMAAT/TOMAAT.py:123`](https://github.com/faustomilletari/TOMAAT-Slicer/blob/80cf25c2f985c38c81ad6c7aaa5b252954604d12/TOMAAT/TOMAAT.py#L123): The discovery request (ServiceDiscoveryLogic.run, TOMAAT.py:725) uses unauthenticated HTTP, so anyone on the network path can return a list of services with attacker-controlled prediction_url/interface_url and descriptions. The subsequent HTTPS check plus fingerprint prompt limits the damage, but the user is choosing a service based on unauthenticated metadata.
  ```
  self.urlBoxManagedConnection = add_textbox("http://tomaat.cloud:8001/discover")
  ```
  Suggestion: Use HTTPS for discovery and/or sign the discovery response; at minimum warn that the service list is unauthenticated.
- **haiku** (minor, medium confidence, quote verified) [`TOMAAT/TOMAAT.py:123`](https://github.com/faustomilletari/TOMAAT-Slicer/blob/80cf25c2f985c38c81ad6c7aaa5b252954604d12/TOMAAT/TOMAAT.py#L123): The default discovery URL uses http://, and requests.get is used directly rather than SSLUtil. An on-path attacker can alter the service list and point the user at attacker-chosen prediction URLs. The consent popup and fingerprint checks limit the impact before upload.
  ```
  self.urlBoxManagedConnection = add_textbox("http://tomaat.cloud:8001/discover")
  ```
  Suggestion: Use https:// for discovery and route it through SSLUtil. Align the README default with the code.

### Trust-on-first-use pinning with certificate and hostname verification disabled
minor; safety; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`TOMAAT/utils/tls.py:110`](https://github.com/faustomilletari/TOMAAT-Slicer/blob/80cf25c2f985c38c81ad6c7aaa5b252954604d12/TOMAAT/utils/tls.py#L110): Fingerprints are fetched over an unauthenticated connection and then pinned (TOMAAT.py:367-375 asks the user to trust them 'in the future'). A MITM present at first contact gets its certificate pinned permanently, after which SSLUtil.get/post use `s.verify = False` with the FingerprintAdapter (tls.py:39-40, 70-71) and all subsequent medical-image uploads go to the attacker. The user is shown only a hash, which they cannot meaningfully check.
  ```
  ctx = ssl.create_default_context()
          ctx.check_hostname = False
          ctx.verify_mode = ssl.CERT_NONE
  ```
  Suggestion: Prefer the system CA store; if self-signed certificates must be supported, require the user to supply/verify the fingerprint out of band and never disable hostname checking silently.

### Unit test registered in CMake but no test class exists
minor; packaging; raised by deepseek, haiku
- **deepseek** (minor, high confidence, quote verified) [`TOMAAT/CMakeLists.txt:27`](https://github.com/faustomilletari/TOMAAT-Slicer/blob/80cf25c2f985c38c81ad6c7aaa5b252954604d12/TOMAAT/CMakeLists.txt#L27): TOMAAT.py defines no TOMAATTest class (only TOMAAT, TOMAATWidget, TOMAATLogic, ServiceDiscoveryLogic, InterfaceDiscoveryLogic), so the registered ctest has nothing to run and will fail or be empty; the extension ships with no automated verification at all.
  ```
  if(BUILD_TESTING)
  
      # Register the unittest subclass in the main script as a ctest.
      # Note that the test will also be available at runtime.
      slicer_add_python_unittest(SCRIPT ${MODULE_NAME}.py)
  ```
  Suggestion: Add a TOMAATTest(ScriptedLoadableModuleTest) class with at least a smoke test, or remove the registration.
- **haiku** (minor, medium confidence, quote verified) [`TOMAAT/CMakeLists.txt:31`](https://github.com/faustomilletari/TOMAAT-Slicer/blob/80cf25c2f985c38c81ad6c7aaa5b252954604d12/TOMAAT/CMakeLists.txt#L31): TOMAAT/CMakeLists.txt registers TOMAAT.py as a Python unittest, but the module contains no ScriptedLoadableModuleTest subclass, and the Testing/Python CMake file has its test commented out. The CTest entry therefore tests nothing.
  ```
  slicer_add_python_unittest(SCRIPT ${MODULE_NAME}.py)
  ```
  Suggestion: Add a real test class, for example for the base64 and fiducial encoding helpers and the discovery-data parsing, or remove the registration.

### Upload and response handling block the GUI thread with no cancel
minor; soundness; raised by haiku
- **haiku** (minor, high confidence, quote verified, other lines) [`TOMAAT/TOMAAT.py:224`](https://github.com/faustomilletari/TOMAAT-Slicer/blob/80cf25c2f985c38c81ad6c7aaa5b252954604d12/TOMAAT/TOMAAT.py#L224): The upload uses a synchronous SSLUtil.post, and the progress dialog has its cancel button disabled (setCancelButton(0)). Large volumes freeze Slicer until the request completes or times out.
  ```
  try:
              logic.run(self.widgets, self.predictionUrl, progress_bar)
  ```
  Suggestion: Run the upload in a worker thread or process, and offer a working cancel option.

### Upload runs on the GUI thread with a non-cancellable progress dialog that is never closed on error
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`TOMAAT/TOMAAT.py:352`](https://github.com/faustomilletari/TOMAAT-Slicer/blob/80cf25c2f985c38c81ad6c7aaa5b252954604d12/TOMAAT/TOMAAT.py#L352): The whole base64 encoding and HTTP POST (potentially hundreds of MB) executes synchronously in the GUI thread, freezing Slicer, and the progress dialog has no cancel button. If the request fails, the dialog is never closed and the exception text is discarded, so the user cannot tell what went wrong.
  ```
  progress_bar = slicer.util.createProgressDialog(labelText="Uploading to remote server",
                                                        windowTitle="Uploading...")
            progress_bar.setCancelButton(0)
  
            try:
                logic.run(self.widgets, self.predictionUrl, progress_bar)
  ```
  Suggestion: Run the transfer in a slicer.util.ProgressDialog/cliNode or a worker thread, keep the cancel button, close the dialog in a finally block, and show the exception message.


## Reviewer summaries

### DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`): needs fixes
Data transmission is disclosed and gated by an explicit Submit/Stop dialog, and GPL-3.0 is present, so distribution permission is clear. However, `utils/dependencies.py` is imported at module import and silently runs `slicer.util.pip_install` for requests_toolbelt and pyOpenSSL, changing Slicer's shared Python environment for every user at startup. The server response field `data['label']` is used unsanitised in a file path, allowing a malicious service to write files outside the temp directory. TLS trust is trust-on-first-use with verification disabled while fetching fingerprints, and the fingerprint store is written into the extension install directory. Several Slicer-5 incompatibilities (loadMarkupsFiducialList) and no tests.
Not checked: Could not verify the remote services (tomaat.cloud discovery/prediction endpoints) or the TOMAAT backend's data-retention and privacy behaviour; only the client-side disclosure text was reviewed.; Could not verify whether Slicer bundles requests_toolbelt/pyOpenSSL in the targeted Slicer version, so the exact set of packages actually installed at import is unconfirmed.; Could not run the extension build, ctest, or Slicer to confirm the Slicer-5 API incompatibilities (loadMarkupsFiducialList, loadMarkupsFiducialList removal) empirically.; Could not inspect the binary icon files (TOMAAT.png, TOMAAT_INFO.png) beyond their presence and size.; Could not verify the exact source revision 80cf25c2f985c38c81ad6c7aaa5b252954604d12 against the repository; review is based on the files provided, and the catalog entry pins scm_revision 'master' rather than a fixed commit.; Could not check the repository's CI status, issue tracker, or maintenance activity.
Questions for the author: Why are requests_toolbelt and pyOpenSSL installed at module import instead of being declared as dependencies or installed after user confirmation?; Is the server-supplied 'label' field intended to be used as a filename, and can it be replaced by a locally generated name?; Is the TOMAAT backend service still running, and what are its data-retention and privacy terms?; Is the README statement prohibiting use other than 'having fun' intended as a license restriction on top of GPL-3.0?

### Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`): minor issues
The TOMAAT extension integrates 3D Slicer with cloud-based deep learning segmentation services via HTTP/HTTPS. The repository structure, catalog entry, and license are correct. The code implements certificate checking and SSL verification. The only issue noted is that required Python packages (`requests`, `requests_toolbelt`, `pyOpenSSL`) are installed automatically using `pip_install` at module import time rather than through standard Slicer dependency configuration.
Not checked: Execution of runtime interactions with remote servers (as no remote server is available for testing).

### Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`): needs fixes
The module shows a consent popup before any upload (TOMAAT.py lines 330-342) and uses HTTPS with certificate-fingerprint pinning. The main problems are: a server-controlled label name in receive_label_volume that can write files outside the temp folder, unversioned pip installs at import time into Slicer's shared environment, a README use restriction that conflicts with GPL-3.0, README statements that contradict the code, and a test registration that runs no tests. Needs fixes before wide distribution.
Not checked: Live resolution of scm_revision 'master' and the upstream TOMAAT-Slicer repository state; only the catalog entry and the files provided were inspected.; Remote server behavior, including what the tomaat.cloud services do with uploaded data and whether they return the response types the module expects.; Icon files and TOMAAT.png contents (binary), and the Testing/Python directory contents beyond the CMake file.; Whether slicer.util.pip_install behaves differently across Slicer versions, and whether the referenced Slicer API names are current.; CI or build logs; none were supplied with the submission.

