# AI review: NvidiaAIAssistedAnnotation

> **AI-generated review, not yet checked by a maintainer.** Several AI models (listed below) read this extension's source as text; nothing was run. Findings can be wrong. Quotes were checked automatically against the source; anything marked *unverified* may be invented. A Slicer maintainer's verdict, when there is one, is shown on the dashboard.

- Source: https://github.com/NVIDIA/ai-assisted-annotation-client.git at commit `2706251c9c8444e2a6e7f6fe9943a1a45e2c9da2`
- Context: Extensions Index catalog entry
- Panel: triage (Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`), Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`), DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`))
- Reviewed 2026-12-04T11:21:36Z; cost $0.05

## Overall

| Criterion | deepseek | flash-lite | haiku |
|---|---|---|---|
| safety | concern | ok | concern |
| environment | ok | ok | ok |
| packaging | ok | ok | minor |
| license | ok | ok | ok |
| soundness | concern | ok | concern |
| utility | minor | ok | minor |
| **overall** | needs fixes | no concerns | needs fixes |

## What each reviewer says the extension does

- **deepseek**: Adds an "Nvidia AIAA" Segment Editor effect to 3D Slicer that performs automatic, boundary-point (DEXTR3D) and DeepGrow segmentation by uploading the master volume to a remote NVIDIA Clara AI-Assisted Annotation (AIAA) server and importing the returned labelmap as segments. It is aimed at clinicians/researchers who either run their own AIAA server or use a public one.
- **flash-lite**: The NvidiaAIAssistedAnnotation extension provides a 3D Slicer segment editor effect (NVIDIA AIAA) and Python/C++ client libraries to connect with NVIDIA Clara AIAA servers for AI-assisted image segmentation, annotation, and deepgrow operations.
- **haiku**: A 3D Slicer Segment Editor effect (plus hidden helper module) that sends the master volume to a remote NVIDIA AI-Assisted Annotation (AIAA) server and imports the returned masks as segments. It is aimed at researchers who run their own AIAA server or use the default public servers. The repository also contains C++ and MITK code that the Slicer extension does not build.

## Disagreements (start here)

### D1. Default endpoint is a public third-party server over unencrypted HTTP
partial; category safety; raised by deepseek, haiku; outcome after cross-examination: **not re-checked**
- **deepseek** (major, high confidence, quote verified) [`slicer-plugin/NvidiaAIAA/SegmentEditorNvidiaAIAALib/SegmentEditorEffect.py:84`](https://github.com/NVIDIA/ai-assisted-annotation-client/blob/2706251c9c8444e2a6e7f6fe9943a1a45e2c9da2/slicer-plugin/NvidiaAIAA/SegmentEditorNvidiaAIAALib/SegmentEditorEffect.py#L84): If the user leaves the server field empty (the documented default: slicer-plugin/README.md:19 'If server address is left empty then a default public server will be used'), the master volume is uploaded with plain HTTP to a university-hosted public server. The consent dialog names the address, but the data travels unencrypted over the internet, so anyone on the network path can read the medical image. The same plain-HTTP default also exists in AIAALogic.setServer (line 980, 'http://skull.cs.queensu.ca:8123'), which is inconsistent with the UI default.
  ```
          serverUrl = self.ui.serverComboBox.currentText
          if not serverUrl:
              # Default Slicer AIAA server
              serverUrl = "http://perklabseg.cs.queensu.ca:8000"
  ```
  Suggestion: Ship no default remote server (require the user to enter one), or default to an https:// endpoint; at minimum warn in the consent dialog when the scheme is http.
- **haiku** (minor, medium confidence, quote verified) [`slicer-plugin/NvidiaAIAA/SegmentEditorNvidiaAIAALib/SegmentEditorEffect.py:87`](https://github.com/NVIDIA/ai-assisted-annotation-client/blob/2706251c9c8444e2a6e7f6fe9943a1a45e2c9da2/slicer-plugin/NvidiaAIAA/SegmentEditorNvidiaAIAALib/SegmentEditorEffect.py#L87): If the user leaves the server field empty, serverUrl() returns a university-hosted public server, so the user's volume goes to a host the user did not choose. A consent dialog is shown first, but it has a 'don't show again' option that is stored in settings, and the README concedes that the server has no availability or quality guarantee. The fallback in setServer() points to a different host (skull.cs.queensu.ca), which is inconsistent.
  ```
  serverUrl = "http://perklabseg.cs.queensu.ca:8000"
  ```
  Suggestion: Make the default explicit, state in the dialog which host will receive the data, and make the two defaults consistent. Clarify the data-handling policy of the default servers in the documentation.

### D2. TLS certificate verification disabled for all HTTPS AIAA requests
partial; category safety; raised by deepseek, haiku; outcome after cross-examination: **not re-checked**
- **deepseek** (major, high confidence, quote verified) [`py_client/client_api.py:615`](https://github.com/NVIDIA/ai-assisted-annotation-client/blob/2706251c9c8444e2a6e7f6fe9943a1a45e2c9da2/py_client/client_api.py#L615): Both AIAAUtils.http_method (line 618) and AIAAUtils.http_multipart (line 643) build HTTPS connections with ssl._create_unverified_context(), which disables certificate and hostname validation. This file is copied verbatim into the extension at build time (slicer-plugin/NvidiaAIAA/CMakeLists.txt:6-9), so every Slicer user gets it. A user who configures an https:// AIAA server (the only safe option for patient data) is still exposed to man-in-the-middle interception of the uploaded volume and of the returned labelmap, and cannot detect an impersonated server.
  ```
          if parsed.scheme == 'https':
              logger.debug('Using HTTPS mode')
              # noinspection PyProtectedMember
              conn = httplib.HTTPSConnection(parsed.hostname, parsed.port, context=ssl._create_unverified_context())
  ```
  Suggestion: Use the default verified context (httplib.HTTPSConnection(host, port)) or ssl.create_default_context(); if self-signed certificates must be supported, make it an explicit opt-in setting with a warning.
- **haiku** (major, high confidence, quote verified, other file) [`py_client/client_api.py:618`](https://github.com/NVIDIA/ai-assisted-annotation-client/blob/2706251c9c8444e2a6e7f6fe9943a1a45e2c9da2/py_client/client_api.py#L618): http_method and http_multipart build HTTPSConnection with ssl._create_unverified_context(), which turns off certificate and hostname checks. When a user sets an https:// AIAA server address, the uploaded master volume (and any session data) can be intercepted or redirected by a network attacker, and the attacker can also return forged masks that the user then accepts as a segmentation. The uploaded data is medical imaging.
  ```
  conn = httplib.HTTPSConnection(parsed.hostname, parsed.port, context=ssl._create_unverified_context())
  ```
  Suggestion: Use ssl.create_default_context() (or the Slicer/system CA store) and drop the unverified context. Document any opt-in for self-signed servers, and apply the same change to line 643 in http_multipart.

### D3. `traceback` used but never imported: all error paths raise NameError
partial; category soundness; raised by deepseek, haiku; outcome after cross-examination: **not re-checked**
- **deepseek** (major, high confidence, quote verified) [`slicer-plugin/NvidiaAIAA/SegmentEditorNvidiaAIAALib/SegmentEditorEffect.py:199`](https://github.com/NVIDIA/ai-assisted-annotation-client/blob/2706251c9c8444e2a6e7f6fe9943a1a45e2c9da2/slicer-plugin/NvidiaAIAA/SegmentEditorNvidiaAIAALib/SegmentEditorEffect.py#L199): The module imports json, logging, os, shutil, tempfile, time, numpy, SimpleITK, qt, sitkUtils, slicer, vtk (lines 1-18) but never `traceback`, while traceback.format_exc() is called in every except block (lines 203, 387, 422, 425, 504, 506, 593, 596). When the server is unreachable - the most common failure, e.g. the default public server being down - fetchAIAAModels raises NameError instead of showing the intended message; because it is called from activate() (line 698), activating the effect can fail outright. In the segmentation/annotation/deepgrow handlers the NameError replaces the error dialog, so the user gets no feedback and the failure is only printed to the Python console.
  ```
          except:
              slicer.util.errorDisplay("Failed to fetch models from remote server. "
                                       "Make sure server address is correct and <server_uri>/v1/models "
                                       "is accessible in browser",
                                       detailedText=traceback.format_exc())
  ```
  Suggestion: Add `import traceback` at the top of SegmentEditorEffect.py (and replace the bare `except:` clauses with `except Exception:`).
- **haiku** (major, medium confidence, quote verified) [`slicer-plugin/NvidiaAIAA/SegmentEditorNvidiaAIAALib/SegmentEditorEffect.py:422`](https://github.com/NVIDIA/ai-assisted-annotation-client/blob/2706251c9c8444e2a6e7f6fe9943a1a45e2c9da2/slicer-plugin/NvidiaAIAA/SegmentEditorNvidiaAIAALib/SegmentEditorEffect.py#L422): Several except blocks call traceback.format_exc(). SegmentEditorEffect.py imports only json, logging, os, shutil, tempfile, time and collections, and no 'import traceback' appears in the NvidiaAIAA tree. When a server or segmentation error occurs, the handler raises NameError and the user does not get the intended error dialog. Errors in the segmentation flow then get swallowed or surface as a confusing exception. (Confidence is medium because a star import could in principle provide the name.)
  ```
  slicer.util.errorDisplay(operationDescription + " - " + ae.msg, detailedText=traceback.format_exc())
  ```
  Suggestion: Add 'import traceback' at the top of SegmentEditorEffect.py. Also add it to the fetchAIAAModels handler at line 203.

### D4. Rating of safety
rating dispute; category safety; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by majority: concern (2 of 3)**
Ratings: deepseek concern, flash-lite ok, haiku concern

### D5. Rating of soundness
rating dispute; category soundness; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by majority: concern (2 of 3)**
Ratings: deepseek concern, flash-lite ok, haiku concern


## Findings from some reviewers

### AIAAException does not initialize the base Exception
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`py_client/client_api.py:488`](https://github.com/NVIDIA/ai-assisted-annotation-client/blob/2706251c9c8444e2a6e7f6fe9943a1a45e2c9da2/py_client/client_api.py#L488): Exception.__init__ is never called, so str(exception) is empty and args is unset; any code (or Slicer's error reporting) that formats the exception rather than .msg shows nothing useful.
  ```
  class AIAAException(Exception):
      def __init__(self, error, msg):
          self.error = error
          self.msg = msg
  ```
  Suggestion: Call super().__init__(msg) in __init__.

### Build-tree copy logic tests the wrong path before deleting the real file
minor; soundness; raised by deepseek, haiku
- **deepseek** (minor, high confidence, quote verified) [`slicer-plugin/NvidiaAIAA/SegmentEditorNvidiaAIAA.py:33`](https://github.com/NVIDIA/ai-assisted-annotation-client/blob/2706251c9c8444e2a6e7f6fe9943a1a45e2c9da2/slicer-plugin/NvidiaAIAA/SegmentEditorNvidiaAIAA.py#L33): The guard checks pluginDir + '/client_api.py' but the removal targets pluginDir + '/NvidiaAIAAClientAPI/client_api.py'; the guard is therefore almost always false and the stale copy is not removed before shutil.copy. This only affects developers running from a source checkout (the installed tree is handled by CMake), so impact is limited, but the intent of the code is not met.
  ```
          if os.path.exists(pluginDir + '/../../py_client/client_api.py'):
              logging.info('Running from build tree - update client_api.py')
              if os.path.exists(pluginDir + '/client_api.py'):
                  os.remove(pluginDir + '/NvidiaAIAAClientAPI/client_api.py')
  ```
  Suggestion: Check the same path that is removed, or simply always copy the file when the source exists.
- **haiku** (minor, medium confidence, quote verified) [`slicer-plugin/NvidiaAIAA/SegmentEditorNvidiaAIAA.py:35`](https://github.com/NVIDIA/ai-assisted-annotation-client/blob/2706251c9c8444e2a6e7f6fe9943a1a45e2c9da2/slicer-plugin/NvidiaAIAA/SegmentEditorNvidiaAIAA.py#L35): The check tests pluginDir + '/client_api.py', which is never present, but the removal targets pluginDir + '/NvidiaAIAAClientAPI/client_api.py'. The removal then happens unconditionally before the copy, so the logic is confused. Because this runs at every Slicer startup from a build tree, it can delete and overwrite a file in the module directory.
  ```
  if os.path.exists(pluginDir + '/client_api.py'):
                os.remove(pluginDir + '/NvidiaAIAAClientAPI/client_api.py')
  ```
  Suggestion: Simplify the logic: copy the file only when the source exists and the destination differs. Remove the dead branches for .pyc files.

### Catalog entry tracks the moving 'master' branch with no pinned revision
minor; packaging; raised by deepseek, haiku; **quote not found in source**
- **deepseek** (info, medium confidence, quote no quote) no file cited: The catalog entry uses scm_revision "master" while the review context names commit 2706251c9c8444e2a6e7f6fe9943a1a45e2c9da2. Branch references are permitted by the index policy, but the reviewed source is not pinned, so any future commit on master is published without review. I could not verify that the named commit is the current tip of master.
  Suggestion: Consider pinning scm_revision to a commit or tag for reproducible builds.
- **haiku** (minor, high confidence, quote file not found) [`NvidiaAIAssistedAnnotation.json:1`](https://github.com/NVIDIA/ai-assisted-annotation-client/blob/2706251c9c8444e2a6e7f6fe9943a1a45e2c9da2/NvidiaAIAssistedAnnotation.json#L1): scm_revision is 'master', so the built extension changes whenever the branch changes, and the reviewed source (this commit 2706251c) cannot be tied to what users install. This is allowed by policy but weakens reproducibility and review.
  ```
  "scm_revision": "master",
  ```
  Suggestion: Pin scm_revision to a reviewed commit SHA or a release tag and update it when the source changes.

### Deprecated `cgi` module imported at module load of the shipped client
minor; soundness; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`py_client/client_api.py:31`](https://github.com/NVIDIA/ai-assisted-annotation-client/blob/2706251c9c8444e2a6e7f6fe9943a1a45e2c9da2/py_client/client_api.py#L31): client_api.py is imported at module import time by SegmentEditorEffect.py:18, and cgi.FieldStorage is used in parse_multipart (line 736). The cgi module is deprecated since Python 3.11 and removed in Python 3.13, so on a future Slicer built with Python >= 3.13 the whole effect fails to import and the segment editor effect disappears.
  ```
  import cgi
  ```
  Suggestion: Replace cgi.FieldStorage with the email/multipart parser or a small hand-written multipart parser.

### Long uploads and inference run on the GUI thread
minor; soundness; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`slicer-plugin/NvidiaAIAA/SegmentEditorNvidiaAIAALib/SegmentEditorEffect.py:342`](https://github.com/NVIDIA/ai-assisted-annotation-client/blob/2706251c9c8444e2a6e7f6fe9943a1a45e2c9da2/slicer-plugin/NvidiaAIAA/SegmentEditorNvidiaAIAALib/SegmentEditorEffect.py#L342): createSession/segmentation/dextr3d/deepgrow (lines 1032-1138) perform the whole HTTP transfer synchronously in the Qt slot; the only relief is processEvents() in reportProgress, which re-enters the event loop and lets the user click other UI (including the same buttons) while a multi-minute upload is in flight. The README itself warns of '5-10 minutes for large data sets'.
  ```
      def reportProgress(self, progressPercentage):
          if not self.progressBar:
              self.progressBar = slicer.util.createProgressDialog(windowTitle="Wait...", maximum=100)
          self.progressBar.show()
          self.progressBar.activateWindow()
          self.progressBar.setValue(progressPercentage)
  ```
  Suggestion: Move the network work to a worker thread (e.g. slicer.util.createProgressDialog with a QThread/cli logic) and disable the action buttons while a request is running.

### Model list re-fetched from the server on every parameter-node modification
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`slicer-plugin/NvidiaAIAA/SegmentEditorNvidiaAIAALib/SegmentEditorEffect.py:774`](https://github.com/NVIDIA/ai-assisted-annotation-client/blob/2706251c9c8444e2a6e7f6fe9943a1a45e2c9da2/slicer-plugin/NvidiaAIAA/SegmentEditorNvidiaAIAALib/SegmentEditorEffect.py#L774): updateMRMLFromGUI() (lines 870-896) writes parameters inside StartModify/EndModify, which fires ModifiedEvent, which calls fetchAIAAModels() -> a blocking HTTP GET to the AIAA server on the GUI thread. Changing a model selection or the filter checkbox therefore triggers a network round trip, freezing the UI and hammering the server; with an unreachable server it also hits the NameError above.
  ```
      def onParameterSetNodeModified(self, caller, event):
          logging.debug("Parameter Node Modified: {}".format(event))
          if self.isActivated:
              self.fetchAIAAModels()
  ```
  Suggestion: Only fetch models on explicit user action (the refresh button / server change), or debounce and cache the list.

### No active automated tests for the Slicer module
minor; utility; raised by haiku
- **haiku** (minor, high confidence, quote verified) [`slicer-plugin/NvidiaAIAA/CMakeLists.txt:41`](https://github.com/NVIDIA/ai-assisted-annotation-client/blob/2706251c9c8444e2a6e7f6fe9943a1a45e2c9da2/slicer-plugin/NvidiaAIAA/CMakeLists.txt#L41): The only test in SegmentEditorNvidiaAIAA.py is wired to the build through commented-out lines, so it does not run in CI. The test also downloads sample data and needs a live AIAA server, so it cannot run offline.
  ```
  #slicer_add_python_unittest(SCRIPT ${MODULE_NAME}.py)
  ```
  Suggestion: Add a unit test that mocks the server (or uses a recorded response), and enable the test registration in CMake.

### Self-test depends on a live remote server and is not registered
minor; utility; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`slicer-plugin/NvidiaAIAA/SegmentEditorNvidiaAIAA.py:212`](https://github.com/NVIDIA/ai-assisted-annotation-client/blob/2706251c9c8444e2a6e7f6fe9943a1a45e2c9da2/slicer-plugin/NvidiaAIAA/SegmentEditorNvidiaAIAA.py#L212): The test asserts exact volumes produced by a remote model, so it can only pass with a reachable AIAA server and a specific model version; the ctest registration is commented out (slicer-plugin/NvidiaAIAA/CMakeLists.txt:41 '#slicer_add_python_unittest(SCRIPT ${MODULE_NAME}.py)'), so no automated test runs in the extension build. There is therefore no regression coverage for the module.
  ```
          self.delayDisplay("Check a few numerical results")
          self.assertEqual(round(segStatLogic.statistics["Tumor", "LM volume cc"]), 16)
          self.assertEqual(round(segStatLogic.statistics["Background", "LM volume cc"]), 3010)
  ```
  Suggestion: Add a test that exercises the client/parsing logic against a local mock server, and register it with slicer_add_python_unittest.

### Uploaded volumes are retained on the remote server; sessions are never closed
minor; safety; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`slicer-plugin/NvidiaAIAA/SegmentEditorNvidiaAIAALib/SegmentEditorEffect.py:703`](https://github.com/NVIDIA/ai-assisted-annotation-client/blob/2706251c9c8444e2a6e7f6fe9943a1a45e2c9da2/slicer-plugin/NvidiaAIAA/SegmentEditorNvidiaAIAALib/SegmentEditorEffect.py#L703): closeAllSessions() (lines 1058-1071) is never called, so when AIAA sessions are enabled the uploaded volume stays on the remote server until the server-side expiry, and the local temp copy is only removed by AIAALogic.__del__. Users are not told how long their data is kept.
  ```
      def deactivate(self):
          logging.debug('NVidia AIAA effect deactivated')
          self.isActivated = False
          self.observeSegmentation(False)
          self.observeParameterNode(False)
          self.reset()
  ```
  Suggestion: Call closeAllSessions() on effect deactivation / application close and document the server-side retention policy.


## Reviewer summaries

### DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`): needs fixes
The Slicer side is a conventional ScriptedLoadableModule + segment editor effect; no obfuscation, no package installation, no PyTorch, no bundled binaries, and BSD-3-Clause licensing with third-party notices is present. The main problems are privacy/transport related: the default server is a public third-party host over plain HTTP, and the shipped client disables TLS certificate verification for HTTPS, so medical volumes can be intercepted or sent to an unverified endpoint. There is also a real correctness bug: `traceback` is used but never imported, so every error path raises NameError and users see no error message. Recommendation: needs fixes.
Not checked: cpp-client C++ sources (client.cpp, aiaautils.cpp, curlutils.cpp, tools/*) - not read; they are not built by the Slicer extension (root CMakeLists.txt:36-41 returns before add_subdirectory(cpp-client)), so they do not ship to Slicer users; mitk-plugin sources - not read; not part of the Slicer extension build; docs/*.rst and py_client/test_aiaa_server.py - not read; Binary test data (py_client/test-data/*.png, *.nii.gz, slicer-plugin/*.jpg) - not inspected; Whether the hard-coded default servers (perklabseg.cs.queensu.ca:8000, skull.cs.queensu.ca:8123) are still online, and whether the master branch tip equals the stated commit 2706251; CI/build results for this extension on the Slicer build factory - no build logs available to me; Whether the remote AIAA server or its models have any validation/regulatory documentation - not verifiable from this repository
Questions for the author: Why is ssl._create_unverified_context() used for HTTPS connections, and can it be replaced with a verified default context?; Should the extension really default to a public plain-HTTP server, or should the user be required to enter their own (https) server address?; How long does the AIAA server retain an uploaded volume, and can closeAllSessions() be called when the effect is deactivated or Slicer exits?

### Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`): no concerns
The NvidiaAIAssistedAnnotation extension provides a 3D Slicer segment editor effect and client utilities for NVIDIA AI-Assisted Annotation servers. The code and catalog entry comply with all Slicer Extensions Index requirements and coding guidelines. 🟢 Recommend merge.
Not checked: Full build and execution test of the C++/ITK/Poco dependencies and remote AIAA server interactions.

### Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`): needs fixes
The Slicer-facing Python code is small and mostly conventional. It is a ScriptedLoadableModule with a settings panel, and it asks before uploading the volume. I found two concrete problems. First, client_api.py disables TLS certificate verification for HTTPS, so patient images can be sent to an unauthenticated peer. Second, SegmentEditorEffect.py calls traceback.format_exc() in its error handlers without importing traceback, so error reporting can itself fail. Default server URLs point to third-party university hosts. The catalog entry uses the branch "master" rather than a pinned revision. Licensing (BSD-style, with third-party notices) appears permissive. I could not run or build anything, and I did not read the C++ or MITK code.
Not checked: The C++ client (cpp-client/src/client.cpp, aiaautils.cpp, curlutils.cpp), the MITK plugin, and the tools were not read. They are not part of the Slicer extension build, but the upstream repository also contains them.; The full contents of SegmentEditorEffect.py between lines 431 and 940 (the segmentation, annotation and deepgrow UI handlers) were not read in full. Only the handler and logic sections were inspected.; The SegmentEditorEffect.ui file and the PNG resources were not opened. Only their presence in the file list was confirmed.; No Slicer build, load test, or AIAA server connection was run. The 30 MB test image was not inspected.; The exact revision 2706251c... was not resolved. The catalog entry tracks 'master', so the reviewed contents may differ from the commit named in the task.; I did not confirm whether a star import from SegmentEditorEffects supplies 'traceback', so finding about traceback is medium confidence.
Questions for the author: Why is ssl._create_unverified_context() used for HTTPS? Can certificate verification be enabled, at least for the default servers?; Please add 'import traceback' to SegmentEditorEffect.py, or confirm that the error handlers are tested.; Which host is the intended default server, perklabseg.cs.queensu.ca or skull.cs.queensu.ca? Is there a data-retention policy for the public servers?; Can the catalog entry pin scm_revision to a reviewed commit or release tag rather than 'master'?; Can the commented-out unit test be enabled, and can the README add a clinical-use disclaimer and model provenance information?

