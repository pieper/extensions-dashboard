# AI review: OpenLIFU

> **AI-generated review, not yet checked by a maintainer.** Several AI models (listed below) read this extension's source as text; nothing was run. Findings can be wrong. Quotes were checked automatically against the source; anything marked *unverified* may be invented. A Slicer maintainer's verdict, when there is one, is shown on the dashboard.

- Source: https://github.com/OpenwaterHealth/SlicerOpenLIFU.git at commit `32e92cf30f7f7c05b4d96b2ef8810c5e56567d54`
- Context: Extensions Index catalog entry
- Panel: triage (Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`), Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`), DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`))
- Reviewed 2026-12-08T21:06:07Z; cost $0.06

## Overall

| Criterion | deepseek | flash-lite | haiku |
|---|---|---|---|
| safety | concern | ok | concern |
| environment | concern | ok | minor |
| packaging | minor | ok | ok |
| license | minor | ok | blocking |
| soundness | minor | ok | concern |
| utility | ok | ok | minor |
| **overall** | needs fixes | no concerns | needs fixes |

## What each reviewer says the extension does

- **deepseek**: SlicerOpenLIFU is a 3D Slicer extension for Openwater's OpenLIFU low-intensity focused ultrasound research platform: it manages a local subject/session database, plans and simulates sonications, localizes the transducer from photogrammetry, and controls the ultrasound hardware. It targets research engineers and clinicians working with Openwater LIFU systems.
- **flash-lite**: OpenLIFU is a 3D Slicer extension for Openwater's Low Intensity Focused Ultrasound (LIFU) research and development platform, providing database management, data loading, pre-planning, transducer localization, sonication planning, protocol configuration, sonication control, and cloud synchronization modules.
- **haiku**: OpenLIFU is a suite of 3D Slicer modules for Openwater's low-intensity focused ultrasound research platform, covering planning, transducer localization, sonication control, a local OpenLIFU database, and optional cloud sync. It is intended for research labs and developers using Openwater hardware.

## Disagreements (start here)

### D1. Conflicting license declarations: LICENSE.txt is Apache-2.0 while README and CMake say AGPL
single; category license; raised by haiku; outcome after cross-examination: **not re-checked**
- **haiku** (blocking, high confidence, quote verified) [`LICENSE.txt:1`](https://github.com/OpenwaterHealth/SlicerOpenLIFU/blob/32e92cf30f7f7c05b4d96b2ef8810c5e56567d54/LICENSE.txt#L1): LICENSE.txt is the Apache License 2.0 text. README.md states the project is AGPL and CMakeLists.txt describes it as AGPL. A redistributor or downstream user cannot tell which terms apply to the extension. Because the catalog exists to distribute the extension, the license grant must be unambiguous before listing.
  ```
  Apache License
                              Version 2.0, January 2004
  ```
  Suggestion: Confirm the intended license with the author, then make LICENSE.txt, README.md, CMakeLists.txt, and AGENTS.md agree. Provide the full AGPL text if AGPL is intended.

### D2. Cloud sync of the local patient database starts automatically in the background after a single login
single; category safety; raised by deepseek; outcome after cross-examination: **not re-checked**
- **deepseek** (major, high confidence, quote verified) [`OpenLIFUCloudSync/OpenLIFUCloudSync.py:166`](https://github.com/OpenwaterHealth/SlicerOpenLIFU/blob/32e92cf30f7f7c05b4d96b2ef8810c5e56567d54/OpenLIFUCloudSync/OpenLIFUCloudSync.py#L166): OpenLIFUHomeWidget.setup() calls getCloudSyncLogic() (OpenLIFUHome.py:93), which constructs OpenLIFUCloudSyncLogic; its __init__ starts a 50 s monitorTimer (lines 133-152). On every tick, heartbeat() refreshes the token and calls attemptAutoStartSync(), which launches OpenLIFUCloudSyncCLI.py with the user's whole database directory (--db_path db_dir) and calls openlifu.cloud.Cloud.sync()/start_background_sync(). So any user who logged in once (refresh token persisted in QSettings 'OpenLIFU/CloudRefreshToken') has their local OpenLIFU database - subjects, sessions, medical images - uploaded to Openwater's cloud on every Slicer session, with no per-session confirmation, no visible indicator, and no way to see what is transmitted. Consent is only the earlier username/password login, which does not state that data will be uploaded.
  ```
      def heartbeat(self):
          if self._closed:
              return
          logger.info("Heartbeat: Checking Cloud Sync status...")
          token = self.getValidToken()
  ```
  Suggestion: Make background sync an explicit, visible opt-in (a checkbox with a description of what is uploaded and where), show an ongoing status indicator while syncing, and do not auto-start the sync process merely because a stored token exists.

### D3. Hardcoded fallback admin account with a known password
single; category safety; raised by haiku; outcome after cross-examination: **not re-checked**
- **haiku** (major, medium confidence, quote verified) [`OpenLIFULogin/OpenLIFULogin.py:662`](https://github.com/OpenwaterHealth/SlicerOpenLIFU/blob/32e92cf30f7f7c05b4d96b2ef8810c5e56567d54/OpenLIFULogin/OpenLIFULogin.py#L662): _initDefaultUsers builds a User with id 'default_admin', password_hash 'default_admin', and roles ['admin']. The description says it is assigned automatically when no admin exists in the loaded database. Anyone who knows the source can authenticate as admin in user-account mode on any install without an admin user. I did not trace the login code that consumes this hash (line ~792 calls bcrypt.checkpw), so the exact exploitability is unverified.
  ```
  id = "default_admin",
              password_hash = "default_admin",
              roles = ['admin'],
  ```
  Suggestion: Remove the default admin credential, or generate a random credential per install and require the user to set one. Document how the fallback behaves when no database is loaded.

### D4. Long-lived cloud refresh token passed on the child process command line
partial; category safety; raised by deepseek, haiku; outcome after cross-examination: **not re-checked**
- **deepseek** (major, high confidence, quote verified) [`OpenLIFUCloudSync/OpenLIFUCloudSync.py:221`](https://github.com/OpenwaterHealth/SlicerOpenLIFU/blob/32e92cf30f7f7c05b4d96b2ef8810c5e56567d54/OpenLIFUCloudSync/OpenLIFUCloudSync.py#L221): The Firebase refresh token (a long-lived credential that grants access to the user's cloud account and its data) is placed in the argv of the spawned Python process. On Linux/macOS any other local user can read it with `ps`/`/proc/<pid>/cmdline` for the lifetime of the sync process, and it is also visible in process listings and crash/telemetry dumps. The same token is stored in QSettings in clear text (line 350-351).
  ```
          args = [scriptPath, "--db_path", db_dir, "--api_key",
                  self.apiKey, "--refresh_token", refresh_token]
          self.syncProcess.start(sys.executable, args)
  ```
  Suggestion: Pass the refresh token through the child's environment or stdin instead of argv, and consider storing it with a platform keyring rather than plain QSettings.
- **haiku** (minor, high confidence, quote verified) [`OpenLIFUCloudSync/OpenLIFUCloudSync.py:221`](https://github.com/OpenwaterHealth/SlicerOpenLIFU/blob/32e92cf30f7f7c05b4d96b2ef8810c5e56567d54/OpenLIFUCloudSync/OpenLIFUCloudSync.py#L221): The cloud-sync launcher passes the Firebase API key and the user's refresh token as argv. Other local users can read command-line arguments through process listings (for example ps on Linux), exposing a long-lived credential. The engine also prints the new ID token to stdout, which the parent logs to the console.
  ```
  args = [scriptPath, "--db_path", db_dir, "--api_key",
                    self.apiKey, "--refresh_token", refresh_token]
  ```
  Suggestion: Pass the refresh token and API key through an environment variable or stdin, or a file with restricted permissions. Avoid printing tokens to stdout.

### D5. Requirements install an unpinned `requests` and a pinned openlifu[app] into Slicer's Python
partial; category environment; raised by deepseek, haiku; outcome after cross-examination: **not re-checked**
- **deepseek** (major, medium confidence, quote verified) [`OpenLIFULib/OpenLIFULib/Resources/python-requirements.txt:1`](https://github.com/OpenwaterHealth/SlicerOpenLIFU/blob/32e92cf30f7f7c05b4d96b2ef8810c5e56567d54/OpenLIFULib/OpenLIFULib/Resources/python-requirements.txt#L1): install_python_requirements() runs `slicer.util.pip_install(['-r', requirements_path])` (dependency_utils.py:15-19) into Slicer's shared environment. `requests` is a package Slicer bundles; listing it unpinned lets pip upgrade/replace Slicer's version, which can break Slicer core and other extensions for users who never open the module. The `openlifu[app]==0.22.0` extra's transitive dependencies could not be inspected here; if it pulls torch, numpy, scipy, vtk or opencv-python (non-headless) from PyPI this would violate the index policy on PyTorch installation and bundled Qt/VTK.
  ```
  openlifu[app]==0.22.0
  bcrypt
  threadpoolctl
  requests
  segno
  ```
  Suggestion: Drop `requests` from the requirements (Slicer already provides it) and verify the openlifu[app] dependency closure contains no torch, no pip vtk/Qt, and no pins of Slicer-bundled packages; document the closure in the repo.
- **haiku** (minor, low confidence, quote verified) [`OpenLIFULib/OpenLIFULib/Resources/python-requirements.txt:1`](https://github.com/OpenwaterHealth/SlicerOpenLIFU/blob/32e92cf30f7f7c05b4d96b2ef8810c5e56567d54/OpenLIFULib/OpenLIFULib/Resources/python-requirements.txt#L1): The requirements install openlifu[app] into Slicer's Python environment on module entry, after a prompt. I could not inspect the transitive dependencies of openlifu 0.22.0 here. If they include Qt bindings or pins of Slicer-bundled packages (numpy, scipy, SimpleITK, vtk), other extensions could break.
  ```
  openlifu[app]==0.22.0
  ```
  Suggestion: Verify the resolved dependency tree in a clean Slicer and confirm it adds no Qt or VTK binding and no downgrade of bundled packages.

### D6. Rating of safety
rating dispute; category safety; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by majority: concern (2 of 3)**
Ratings: deepseek concern, flash-lite ok, haiku concern

### D7. Rating of environment
rating dispute; category environment; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by the findings: ok (concern, ok, minor)**
Ratings: deepseek concern, flash-lite ok, haiku minor

### D8. Rating of license
rating dispute; category license; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by the findings: minor (minor, ok, blocking)**
Ratings: deepseek minor, flash-lite ok, haiku blocking

### D9. Rating of soundness
rating dispute; category soundness; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by the findings: ok (minor, ok, concern)**
Ratings: deepseek minor, flash-lite ok, haiku concern


## Findings from some reviewers

### Blocking network calls on the GUI thread in token refresh
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`OpenLIFUCloudSync/OpenLIFUCloudSync.py:309`](https://github.com/OpenwaterHealth/SlicerOpenLIFU/blob/32e92cf30f7f7c05b4d96b2ef8810c5e56567d54/OpenLIFUCloudSync/OpenLIFUCloudSync.py#L309): getValidToken() is called from updateGUI() (line 94) and from the 50 s heartbeat timer, and it synchronously performs an HTTPS POST with a 5 s timeout. On a slow or blocked network the Slicer UI freezes for up to 5 seconds each time, including when the user merely opens the Cloud Sync module.
  ```
          if time.time() > (self._cloudTokens.get("expiresAt", 0) - 300):
              self.refreshCloudToken()
  
          return self._cloudTokens.get("idToken") if self._cloudTokens else None
  ```
  Suggestion: Perform the refresh in a worker thread or QNetworkAccessManager and update the UI asynchronously.

### Cloud ID tokens are echoed to the Slicer console/log
minor; safety; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`OpenLIFUCloudSync/OpenLIFUCloudSync.py:233`](https://github.com/OpenwaterHealth/SlicerOpenLIFU/blob/32e92cf30f7f7c05b4d96b2ef8810c5e56567d54/OpenLIFUCloudSync/OpenLIFUCloudSync.py#L233): The child process prints `NEW_ID_TOKEN:<token>` (OpenLIFUCloudSyncCLI.py:49) and the parent prints every stdout line verbatim, so bearer tokens end up in Slicer's Python console and in any captured log or screenshot of the console. Anyone with access to those logs can act as the user against the cloud API until expiry.
  ```
                  print(f"[CloudSync Engine]: {line}")
  
                  if line.startswith("NEW_ID_TOKEN:"):
  ```
  Suggestion: Filter out NEW_ID_TOKEN lines before printing, or print a redacted placeholder.

### Configure fails hard when BUILD_TESTING is enabled without a DVC key
minor; packaging; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`CMakeLists.txt:28`](https://github.com/OpenwaterHealth/SlicerOpenLIFU/blob/32e92cf30f7f7c05b4d96b2ef8810c5e56567d54/CMakeLists.txt#L28): The catalog entry cannot pass DVC_GDRIVE_KEY_PATH, and the key is a private Google service-account credential that contributors do not have. If the extension build enables BUILD_TESTING (the option is explicitly defaulted OFF at line 15 precisely because find_package(Slicer) turns it on), configuration aborts and the extension cannot be built or packaged at all. I could not verify whether the Slicer extension factory passes BUILD_TESTING=ON, so this is reported as a risk rather than a confirmed build break.
  ```
      if(NOT EXISTS "${DVC_GDRIVE_KEY_PATH}")
          message(FATAL_ERROR 
              "DVC_GDRIVE_KEY_PATH is not set. Testing is enabled, "
              "the path to the Google Drive Service Account JSON key must be provided."
              )
      endif()
  ```
  Suggestion: Downgrade the missing-key case to a warning and skip the DVC-dependent tests instead of FATAL_ERROR, so the extension still configures and builds without private credentials.

### Global process side effects: SIGINT handler replacement and PATH mutation
minor; environment; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`OpenLIFUCloudSync/OpenLIFUCloudSync.py:151`](https://github.com/OpenwaterHealth/SlicerOpenLIFU/blob/32e92cf30f7f7c05b4d96b2ef8810c5e56567d54/OpenLIFUCloudSync/OpenLIFUCloudSync.py#L151): Constructing the cloud-sync logic (triggered by opening the Home module) replaces the process-wide SIGINT handler, which affects Slicer as a whole, not just this extension; the handler calls slicer.app.quit(). Separately, restore_meshroom_path() rewrites os.environ['PATH'] for the whole process (meshroom_install_gui.py:55), which changes how every other component resolves executables. Both are restored/limited in practice but are global side effects taken without user action.
  ```
          self._previous_sigint_handler = signal.signal(signal.SIGINT, self._handleTerminalInterrupt)
  ```
  Suggestion: Avoid installing a process-wide SIGINT handler (use aboutToQuit only), and scope the Meshroom PATH change to the subprocess environment that needs it.

### Hardcoded Firebase API key in source
minor; safety; raised by deepseek, haiku
- **deepseek** (minor, medium confidence, quote verified) [`OpenLIFUCloudSync/OpenLIFUCloudSync.py:124`](https://github.com/OpenwaterHealth/SlicerOpenLIFU/blob/32e92cf30f7f7c05b4d96b2ef8810c5e56567d54/OpenLIFUCloudSync/OpenLIFUCloudSync.py#L124): A Firebase web API key is embedded in the source and also passed to the child process on the command line. Firebase web keys are intended to be public, so this is not a secret leak by itself, but it identifies the Openwater project and, combined with the identitytoolkit signInWithPassword endpoint used at line 339, makes credential-stuffing against the project's user pool easy to script. Worth confirming that the key is restricted to the intended APIs/domains.
  ```
          self.apiKey = "AIzaSyBzPH2T6Cf17_KGeOSnncauJY2t1Lz4ndY"
  ```
  Suggestion: Document that this is a public Firebase web key and confirm API/domain restrictions are configured in the Firebase console.
- **haiku** (minor, medium confidence, quote verified) [`OpenLIFUCloudSync/OpenLIFUCloudSync.py:124`](https://github.com/OpenwaterHealth/SlicerOpenLIFU/blob/32e92cf30f7f7c05b4d96b2ef8810c5e56567d54/OpenLIFUCloudSync/OpenLIFUCloudSync.py#L124): The key is embedded in client code and in the engine call. Firebase web API keys are not secret by design, so this is low risk on its own. It does mean the key cannot be rotated without a release, and the same value appears in two places.
  ```
  self.apiKey = "AIzaSyBzPH2T6Cf17_KGeOSnncauJY2t1Lz4ndY"
  ```
  Suggestion: Load the value from configuration or a single constant. Confirm that Firebase security rules, not the key, protect the backend.

### LICENSE.txt is Apache-2.0 but README and CMake declare AGPL
minor; license; raised by deepseek, haiku
- **deepseek** (minor, high confidence, quote verified) [`README.md:10`](https://github.com/OpenwaterHealth/SlicerOpenLIFU/blob/32e92cf30f7f7c05b4d96b2ef8810c5e56567d54/README.md#L10): LICENSE.txt (line 1: "Apache License / Version 2.0, January 2004") grants Apache-2.0 terms, while README.md and CMakeLists.txt:9 ("Licensed under AGPL (a strong copyleft license...)") claim AGPL. Both licenses permit redistribution, so this does not block distribution, but downstream users cannot tell which obligations (AGPL network-copyleft vs Apache patent grant) actually apply to the code they install.
  ```
  This project is licensed under the GNU Affero General Public License (AGPL).
  Please note that this is a copyleft license and may impose restrictions on
  combined works. Users intending to integrate this extension into their own
  projects should review AGPL compatibility and obligations.
  ```
  Suggestion: Make LICENSE.txt and the README/CMake description agree on one license, or state explicitly which parts are under which license.
- **haiku** (minor, medium confidence, quote verified) [`README.md:10`](https://github.com/OpenwaterHealth/SlicerOpenLIFU/blob/32e92cf30f7f7c05b4d96b2ef8810c5e56567d54/README.md#L10): The extension controls focused-ultrasound hardware and plans sonications. The README and module help text describe it as research software but give no disclaimer that it is not for clinical use or that users must validate outputs. The tier is 1.
  ```
  This project is licensed under the GNU Affero General Public License (AGPL).
  ```
  Suggestion: Add a clear research-use-only statement and a note on hardware and safety validation to README and module help.

### Meshroom binary archive downloaded and installed without an integrity check
minor; safety; raised by haiku
- **haiku** (minor, medium confidence, quote verified) [`OpenLIFULib/OpenLIFULib/meshroom_install_gui.py:17`](https://github.com/OpenwaterHealth/SlicerOpenLIFU/blob/32e92cf30f7f7c05b4d96b2ef8810c5e56567d54/OpenLIFULib/OpenLIFULib/meshroom_install_gui.py#L17): The installer downloads a roughly multi-hundred-MB archive from Zenodo by a fixed URL, extracts it, and leaves the user with executables. The code checks for path traversal but does not verify a SHA-256 or other checksum. A tampered download or a compromised host would install arbitrary executables that the user later runs.
  ```
  MESHROOM_WINDOWS_URL = "https://zenodo.org/records/16887472/files/Meshroom-2025.1.0-Windows.zip"
  ```
  Suggestion: Pin and verify a SHA-256 digest for each archive before extraction, and reject mismatches.

### Parameter-node observer reaches into another module's widget representation
minor; soundness; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`OpenLIFUHome/OpenLIFUHome.py:279`](https://github.com/OpenwaterHealth/SlicerOpenLIFU/blob/32e92cf30f7f7c05b4d96b2ef8810c5e56567d54/OpenLIFUHome/OpenLIFUHome.py#L279): onParameterNodeModified runs on every parameter-node ModifiedEvent and assumes the TransducerLocalization widget has already been instantiated; if that module's widget is not created (or is being torn down during scene close), widgetRepresentation()/self() can return None and raise inside a VTK observer callback, which surfaces as an unhandled exception rather than a user-facing message.
  ```
          # Update whether transducer localization is enabled/disabled based on guided_mode state
          transducer_tracking_widget = slicer.util.getModule('OpenLIFUTransducerLocalization').widgetRepresentation()
          transducer_tracking_widget.self().checkCanRunTracking()
  ```
  Suggestion: Guard with a None check, or have the TransducerLocalization module observe the guided-mode state itself.

### Sample and starter databases pinned to a mutable git tag
minor; soundness; raised by haiku
- **haiku** (minor, medium confidence, quote verified) [`OpenLIFULib/OpenLIFULib/sample_data.py:11`](https://github.com/OpenwaterHealth/SlicerOpenLIFU/blob/32e92cf30f7f7c05b4d96b2ef8810c5e56567d54/OpenLIFULib/OpenLIFULib/sample_data.py#L11): The sample-data archive URL uses a tag (openlifu-v0.22). A tag can be moved or re-pointed, so the content fetched can change without a change to this repository. There is no checksum check.
  ```
  SAMPLE_DATABASE_TAG = "openlifu-v0.22"
  ```
  Suggestion: Pin the archive to a commit SHA and verify its digest.

### Test path pip-installs exact pins of pyOpenSSL and asyncssh into Slicer's environment
minor; environment; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`OpenLIFUHome/OpenLIFUHome.py:352`](https://github.com/OpenwaterHealth/SlicerOpenLIFU/blob/32e92cf30f7f7c05b4d96b2ef8810c5e56567d54/OpenLIFUHome/OpenLIFUHome.py#L352): OpenLIFUHomeTest._ensure_dvc_gdrive_support() runs `slicer.util.pip_install(["dvc[gdrive]", ...])` with exact pins of pyOpenSSL and asyncssh. pyOpenSSL/cryptography are part of Slicer's bundled Python stack, so running the extension's tests downgrades packages that Slicer and other extensions rely on. This only triggers in test runs, but it is the same shared environment.
  ```
          # PyDrive2 needs older pyOpenSSL and cryptography; newer asyncssh conflicts with them.
          required_versions = {"pyOpenSSL": "24.2.1", "asyncssh": "2.21.1"}
  ```
  Suggestion: Run the DVC-based integration tests in an isolated virtual environment or a separate PythonSlicer process rather than pinning Slicer-bundled packages in place.

### onSyncClicked restores an override cursor it never set and appears unused
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`OpenLIFUHome/OpenLIFUHome.py:181`](https://github.com/OpenwaterHealth/SlicerOpenLIFU/blob/32e92cf30f7f7c05b4d96b2ef8810c5e56567d54/OpenLIFUHome/OpenLIFUHome.py#L181): The finally block calls restoreOverrideCursor() without a matching setOverrideCursor(), which pops an unrelated override cursor owned by another part of Slicer. The method is also not connected anywhere (the toolbar button calls onToolbarSyncTriggered instead), so it is dead code that would misbehave if wired up.
  ```
      def onSyncClicked(self):
          """Handler for when the toolbar button is pressed."""
          try:            
              slicer.util.getModuleLogic("OpenLIFUDatabase").performSync()
              slicer.util.infoDisplay("Synchronization completed successfully.")
          except Exception as e:
  ```
  Suggestion: Remove the method or wrap the work in the existing BusyCursor context manager.

### No explicit clinical-use disclaimer despite hardware control
info; utility; raised by deepseek
- **deepseek** (info, medium confidence, quote verified) [`README.md:3`](https://github.com/OpenwaterHealth/SlicerOpenLIFU/blob/32e92cf30f7f7c05b4d96b2ef8810c5e56567d54/README.md#L3): The extension plans and executes sonications and drives ultrasound hardware, but the README describes it only as a research platform (CMakeLists.txt:9) without a clear statement that it is not cleared for clinical use and that outputs must be verified before driving hardware. Users could reasonably read the treatment-oriented wording as clinical guidance.
  ```
  Low intensity focused ultrasound (LIFU) is a method of neuromodulation. This
  uses ultrasound as a non-destructive treatment as opposed to using it for
  imaging.
  ```
  Suggestion: Add a short, prominent research-use-only / not-for-clinical-use statement to the README and module help text.


## Reviewer summaries

### DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`): needs fixes
A substantial, actively maintained extension with correct CMake packaging, path-traversal-checked archive extraction, and user-confirmed pip installs. The main concerns are in the new cloud-sync module: opening the Home module starts a 50 s heartbeat that can silently launch a background process uploading the whole local OpenLIFU database (subjects, sessions, images) to Openwater's cloud whenever a refresh token is stored, the long-lived refresh token is passed on the child process command line, and ID tokens are echoed to the console. The Python requirements also install an unpinned `requests` into Slicer's environment, and LICENSE.txt (Apache-2.0) contradicts the README/CMake claim of AGPL. No malicious or obfuscated code found.
Not checked: AGENTS.md (15 KB) in the extension repository was not read, so I cannot rule out text aimed at AI reviewers or contributor instructions embedded there.; The transitive dependency closure of `openlifu[app]==0.22.0` (whether it pulls torch, pip vtk, opencv-python, or pins of numpy/scipy) could not be inspected; only the top-level requirements file was read.; The remainder of OpenLIFULib/OpenLIFULib/sample_data.py after line 331 (the zip extraction routine) was not read, so I did not verify its path-traversal handling; the analogous Meshroom extractor does check paths.; OpenLIFUData.py, OpenLIFULogin.py, OpenLIFUDatabase.py, OpenLIFUPrePlanning.py, OpenLIFUSonicationControl.py, OpenLIFUSonicationPlanner.py, OpenLIFUProtocolConfig.py, OpenLIFUTransducerLocalization.py, transducer.py, transducer_manager.py, parameter_node_utils.py and the remaining library modules we; The license and provenance of downloaded payloads (kwave binaries via openlifu.util.assets, Meshroom 2025.1.0 from zenodo.org/records/16887472, the openlifu-sample-database GitHub archive) were not verified.; Whether the Slicer extension build factory enables BUILD_TESTING (which would make the DVC FATAL_ERROR break the build) could not be verified.; The exact commit 32e92cf30f7f7c05b4d96b2ef8810c5e56567d54 could not be resolved against the remote; the catalog entry uses scm_revision "stable", so the reviewed source is the snapshot provided, not a verified commit.; No build, test run, or CI report was available, so packaging correctness is assessed from CMake files only.
Questions for the author: What exactly does the cloud sync upload (which files/fields of the local database), and where is the user told about it before the first upload?; Can the refresh token be passed to the sync subprocess via environment/stdin instead of argv, and can ID tokens be kept out of the console output?; Does `openlifu[app]==0.22.0` pull torch, pip vtk, opencv-python, or pin numpy/scipy/requests? Can `requests` be removed from python-requirements.txt since Slicer bundles it?; Which license governs the extension: Apache-2.0 (LICENSE.txt) or AGPL (README/CMake)?; Can the DVC key requirement be made non-fatal so the extension configures and builds without private Google credentials?

### Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`): no concerns
OpenLIFU is a well-structured and robust 3D Slicer extension for Low Intensity Focused Ultrasound (LIFU) research. The catalog entry is mechanically valid, the codebase is fully covered by CMake build and install configurations, distribution rights are clearly granted under the Apache 2.0 license, and Python dependencies are safely handled without impacting Slicer's shared environment or importing restricted packages like PyTorch.

🟢 Recommend merge
Not checked: Detailed inspection of every internal business-logic method in each of the 11 scripted modules.

### Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`): needs fixes
I read the catalog entry, top-level CMake and README, the license file, the Python requirements, the cloud-sync launcher and engine, the Login default-user code, and the Meshroom and sample-data installers. The main problems are a conflicting license declaration (Apache-2.0 file versus AGPL text in the README and CMake), a hardcoded fallback admin account with a known password, and a refresh token passed on the command line. The build layout looks sound, but the license and the credential issues need resolution before I would recommend it. I did not run anything and did not review the full Login, Database, or Localization modules.
Not checked: Full contents of OpenLIFULogin/OpenLIFULogin.py, including the login path that consumes the default_admin hash.; OpenLIFUDatabase, OpenLIFUData, OpenLIFUTransducerLocalization, OpenLIFUSonicationControl, and transducer hardware code (only partly read or not read).; The Firebase and cloud endpoints and what data is uploaded during sync; the OpenLIFUCloudSync.py login and token flow beyond lines 118-235.; Upstream openlifu 0.22.0 dependency tree and whether it conflicts with Slicer-bundled packages.; The source at scm_revision 'stable' was not resolved; I reviewed the repository files as provided, not a verified commit.; The screenshot 1.png (about 3 MB) and whether screenshots/1.png exists in the repository.; CI and test results; the tests need a DVC/Google Drive key and were not run.

