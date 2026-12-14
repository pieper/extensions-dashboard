# AI review: DICOMwebBrowser

> **AI-generated review, not yet checked by a maintainer.** Several AI models (listed below) read this extension's source as text; nothing was run. Findings can be wrong. Quotes were checked automatically against the source; anything marked *unverified* may be invented. A Slicer maintainer's verdict, when there is one, is shown on the dashboard.

- Source: https://github.com/lassoan/SlicerDICOMwebBrowser at commit `01ee03ddf05c7ee08331636923e8180f8f16e5a4`
- Context: Extensions Index catalog entry
- Panel: standard (Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`), Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`), DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`), Claude Haiku 5.5, code only (`anthropic/claude-haiku-5.5`))
- Reviewed 2026-12-14T09:17:53Z; cost $0.05

## Overall

| Criterion | deepseek | flash-lite | haiku |
|---|---|---|---|
| safety | concern | ok | minor |
| environment | concern | ok | minor |
| packaging | ok | ok | ok |
| license | ok | ok | ok |
| soundness | minor | ok | minor |
| utility | minor | ok | minor |
| **overall** | needs fixes | no concerns | minor issues |

## What each reviewer says the extension does

- **deepseek**: A 3D Slicer module that lets a user connect to a DICOMweb server (including Google Cloud Healthcare and Kheops), browse studies/series, and download selected series into the local Slicer DICOM database and scene. It is aimed at researchers and clinicians who retrieve imaging from DICOMweb archives instead of PACS/DICOM file transfer.
- **flash-lite**: The DICOMwebBrowser extension allows 3D Slicer users to browse, search, and download DICOM studies and series from DICOMweb servers and load them into the local Slicer DICOM database or scene.
- **haiku**: DICOMwebBrowser is a 3D Slicer scripted module that connects to DICOMweb (QIDO/WADM/WADO-style) servers, including Google Cloud Healthcare and Kheops, to browse studies and series and download them into the local Slicer DICOM database, optionally loading them into the scene. It is aimed at researchers and clinical-research users who need to retrieve imaging collections from remote DICOM servers.

## Automatic checks (no AI; no vote removes these)

- **check**: Runs code built at run time (exec/eval), [`DICOMwebBrowser/DICOMwebBrowser.py:1023`](https://github.com/lassoan/SlicerDICOMwebBrowser/blob/01ee03ddf05c7ee08331636923e8180f8f16e5a4/DICOMwebBrowser/DICOMwebBrowser.py#L1023): `tester = eval(evalString)`

## Disagreements (start here)

### D1. dicomweb-client is pip-installed into Slicer's shared environment without asking in the not-installed path
partial; category environment; raised by deepseek, haiku; outcome after cross-examination: **real, major (3 of 3)**
- **deepseek** (major, medium confidence, quote verified) [`DICOMwebBrowser/DICOMwebBrowser.py:112`](https://github.com/lassoan/SlicerDICOMwebBrowser/blob/01ee03ddf05c7ee08331636923e8180f8f16e5a4/DICOMwebBrowser/DICOMwebBrowser.py#L112): When the package is missing, opening the module silently runs pip install into Slicer's shared Python environment; only the version-upgrade branch (line 107) asks the user first. dicomweb-client declares its own requirements (requests, pydicom, numpy and similar), so pip may upgrade or downgrade packages Slicer bundles, affecting other modules and users who never open this module. I could not verify dicomweb-client's exact requirement set offline.
  ```
        except ModuleNotFoundError:
          needInstall = True
  
        if needInstall:
          # pythonweb-client 0.50 was broken (https://github.com/MGHComputationalPathology/dicomweb-client/issues/41)
          progressDialog = slicer.util.createProgressDialog(labelText='Upgrading dicomweb-client. This may take a minute...', maximum=0)
  ```
  Suggestion: Show a confirmOkCancelDisplay before installing in the ModuleNotFoundError path too, and consider installing with --no-deps or checking that Slicer-bundled packages are not replaced.
- **haiku** (minor, medium confidence, quote verified) [`DICOMwebBrowser/DICOMwebBrowser.py:112`](https://github.com/lassoan/SlicerDICOMwebBrowser/blob/01ee03ddf05c7ee08331636923e8180f8f16e5a4/DICOMwebBrowser/DICOMwebBrowser.py#L112): If dicomweb_client is absent, the widget setup installs it with slicer.util.pip_install and no confirmation, which can pull transitive dependencies into Slicer's shared Python environment. Only the outdated-version branch asks the user first (line 107). Impact is limited because the package is small and the install runs only when the module is set up.
  ```
        except ModuleNotFoundError:
          needInstall = True
  ```
  Suggestion: Ask for confirmation before installing when the package is missing, as is done for upgrades. Document the pip dependency in the module help.
- haiku on re-check: **rating concern**: DICOMwebBrowser/DICOMwebBrowser.py:103-121. The version-upgrade branch asks first (line 107: `slicer.util.confirmOkCancelDisplay(...)`). The `except ModuleNotFoundError:` branch (lines 112-113) only sets `needInstall = True`, and lines 115-119 then run `slicer.util.pip_install(f'dicomweb-client>={minimumDicomwebClientVersion}')` with no confirmation. This runs at widget setup, not at Slicer startup or import. pip also resolves dicomweb-client's own dependencies into Slicer's shared environment, which can move packages Slicer bundles (e.g. pydicom, requests, numpy). I did not check dicomweb-client's declared requirements, so the size of that effect is unverified. The rubric names installs without user confirmation and package changes that affect other modules, so this is a real environment concern. It is not a safety issue: the source is a well-known PyPI package and the install is not hidden. Deepseek's major is fair. Haiku's minor understates it, since the install is unconfirmed and can change shared packages.
- flash-lite on re-check: **real: yes, minor**: Lines 112-119 of DICOMwebBrowser/DICOMwebBrowser.py show that when dicomweb_client is not installed (ModuleNotFoundError), pip_install runs immediately without prompting the user, unlike the version-upgrade branch which asks first.
- deepseek on re-check: **rating concern**: Verified in DICOMwebBrowser/DICOMwebBrowser.py: the version-too-old branch asks the user (line 107 `if not slicer.util.confirmOkCancelDisplay(f"DICOMweb browser requires installation of dicomweb-client (version {minimumDicomwebClientVersion} or later).\nClick OK to upgrade dicomweb-client and restart the application.")`), but the not-installed branch does not: lines 112-113 `except ModuleNotFoundError:` / `needInstall = True`, then lines 115-119 `if needInstall:` ... `slicer.util.pip_install(f'dicomweb-client>={minimumDicomwebClientVersion}')`. So opening the module on a machine without the package silently runs pip into Slicer's shared Python environment. Mitigating facts I verified: this runs in ScriptedLoadableModuleWidget.setup() (line 96), i.e. only when the user opens the module, not at Slicer startup, and the package is small/pure-Python. Aggravating facts: dicomweb-client declares its own requirements (requests, pydicom, numpy, packaging), so pip can upgrade/downgrade packages Slicer bundles, affecting other extensions and users who never open this module; the progress label even says 'Upgrading dicomweb-client' in the fresh-install case. The rubric lists installation into 

### D2. “Remove from disk” deletes a series from the local DICOM database without confirmation
single; category safety; raised by deepseek; outcome after cross-examination: **real, major (3 of 3)**
- **deepseek** (major, high confidence, quote verified) [`DICOMwebBrowser/DICOMwebBrowser.py:458`](https://github.com/lassoan/SlicerDICOMwebBrowser/blob/01ee03ddf05c7ee08331636923e8180f8f16e5a4/DICOMwebBrowser/DICOMwebBrowser.py#L458): The series table shows the “stored” icon whenever slicer.dicomDatabase.studyForSeries(seriesInstanceUID) is truthy (line 981), which includes series the user imported from a CD, PACS or another extension — not only series this module downloaded. Right-clicking such a row and choosing “Remove from disk” immediately calls removeSeries with no confirmation, so a user can delete their own local DICOM data (and its files) by a single mis-click. The remote-server deletion right below it does ask for confirmation (line 476), which shows the intended pattern.
  ```
      def onRemoveSeriesFromLocalDatabaseContextMenuTriggered(self):
        for uid in self.seriesInstanceUIDWidgets:
          if uid.isSelected():
            seriesInstanceUID = uid.text()
            slicer.dicomDatabase.removeSeries(seriesInstanceUID)
  ```
  Suggestion: Ask for confirmation before removing, e.g. slicer.util.confirmYesNoDisplay("Remove {n} series from the local DICOM database? Files will be deleted."), and/or restrict the action to series this module downloaded.
- haiku on re-check: **rating concern**: DICOMwebBrowser/DICOMwebBrowser.py:458-463: `onRemoveSeriesFromLocalDatabaseContextMenuTriggered` loops over selected widgets and calls `slicer.dicomDatabase.removeSeries(seriesInstanceUID)` with no confirmation, then calls `studiesTableSelectionChanged()`. Compare the remote delete at lines 476-478, which asks `slicer.util.confirmYesNoDisplay`. Line 981 shows `if slicer.dicomDatabase.studyForSeries(seriesInstanceUID):` marks any locally indexed series as stored, not only series this module downloaded. So a user's own imported data can be removed in one click. The action is explicit and labelled, and the module did not create that data, so I rate it major rather than blocking. Whether Slicer's removeSeries also deletes the files on disk is not verifiable from this repository, so the file-deletion part is unverified. Deepseek's description is accurate for the DB removal.
- flash-lite on re-check: **real: yes, minor**: Lines 458-462 of DICOMwebBrowser/DICOMwebBrowser.py show that onRemoveSeriesFromLocalDatabaseContextMenuTriggered calls slicer.dicomDatabase.removeSeries(seriesInstanceUID) directly without any confirmation dialog, whereas remote deletion (lines 476-478) prompts the user.
- deepseek on re-check: **rating concern**: Verified. The 'stored' icon and the enabling of the local-delete action are driven purely by presence in the local DICOM database, not by whether this module downloaded the series: DICOMwebBrowser/DICOMwebBrowser.py:981-983 `if slicer.dicomDatabase.studyForSeries(seriesInstanceUID):` / `self.removeSeriesFromLocalDatabaseAction.enabled = True` / `icon = self.storedlIcon`. The action itself has no confirmation: lines 458-462 `def onRemoveSeriesFromLocalDatabaseContextMenuTriggered(self):` ... `slicer.dicomDatabase.removeSeries(seriesInstanceUID)`, whereas the remote-delete handler right below does ask (line 476 `if not slicer.util.confirmYesNoDisplay("Are you sure you want to delete {0} series from the remote server?".format(len(studySeriesToDelete)),`). slicer.dicomDatabase.removeSeries removes the series from the database and its files from disk, so a series the user imported from a CD/PACS/another extension (and which may be their only copy) can be destroyed by one context-menu click with no confirmation and no undo. I rate this major rather than blocking because the deletion is user-initiated through an explicitly labelled menu item ('Remove from disk', line 363) rather than an a

### D3. Rating of safety
rating dispute; category safety; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled: concern (concern, minor, concern)**
Ratings: deepseek concern, flash-lite ok, haiku minor
- haiku on re-check: **rating concern**: My rating follows D2 (major, real, a user-data removal with no confirmation). I checked only DICOMwebBrowser/DICOMwebBrowser.py lines 95-130, 440-495 and 965-995. I did not inspect the rest of the repository for network transmission or other safety issues, so this rating is limited to what I read. No concealed or malicious behavior was seen in those sections. Flash-lite's ok misses the unconfirmed deletion. Haiku's minor understates it. I judge concern.
- flash-lite on re-check: **rating minor**: The lack of confirmation for local series removal is a minor soundness/usability issue (or minor safety issue under strict interpretation), but does not constitute a blocking safety concern or malicious behavior. Rating ok or minor.
- deepseek on re-check: **rating concern**: Safety rating follows my findings in that category. I inspected the whole module file for exfiltration, code execution and file deletion: network traffic goes only to the DICOMweb server URL the user types (line 580 `self.DICOMwebClient = DICOMwebClient(url=effectiveServerUrl, session=session, headers=headers)`), which is the module's advertised function; no telemetry or crash reporting; the only eval is the fixed reload helper (line 1023 `tester = eval(evalString)` with evalString built from the module name, not user input); os.remove at line 885 only clears the module's own download folder. The one real safety finding is the unconfirmed local series deletion (lines 458-462 with the enabling condition at 981-983), which I rate major. Hence concern, not ok and not blocking.

### D4. Rating of environment
rating dispute; category environment; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled: concern (concern, minor, concern)**
Ratings: deepseek concern, flash-lite ok, haiku minor
- haiku on re-check: **rating concern**: My rating follows D1, which is real and major: an unconfirmed `pip_install` of dicomweb-client into Slicer's shared environment, on the not-installed path (DICOMwebBrowser/DICOMwebBrowser.py:112-119). Since that install can change packages Slicer bundles, flash-lite's ok is not supported. Deepseek's concern is supported. Haiku's minor understates a real shared-environment change that happens without asking. I did not check dicomweb-client's requirement list, so the exact packages affected are unverified.
- flash-lite on re-check: **rating minor**: Installing pip packages on module setup without confirmation when missing is a minor environment/usability concern under Slicer conventions. Rating minor.
- deepseek on re-check: **rating concern**: Environment rating follows D1. The only shared-environment modification I found is the unconfirmed `slicer.util.pip_install(f'dicomweb-client>={minimumDicomwebClientVersion}')` at DICOMwebBrowser/DICOMwebBrowser.py:119, reached from the `except ModuleNotFoundError: needInstall = True` branch at lines 112-113 without any confirmOkCancelDisplay (contrast line 107). It runs in setup() when the module is opened, not at Slicer startup, and there is no torch, no Qt/VTK-bundling package, no sys.path or environment-variable manipulation, no global warning/logging suppression (dicomweb_client.log.configure_logging(2) at line 556 is scoped to the client's own logger). Because the install is unconfirmed and can pull/upgrade Slicer-bundled packages (requests, pydicom, numpy) for all users of that Slicer install, I rate environment concern rather than ok.


## Findings all reviewers agree on

### Use of eval() for reloading test class
minor; soundness; raised by deepseek, flash-lite, haiku
- **deepseek** (info, high confidence, quote verified) [`DICOMwebBrowser/DICOMwebBrowser.py:1020`](https://github.com/lassoan/SlicerDICOMwebBrowser/blob/01ee03ddf05c7ee08331636923e8180f8f16e5a4/DICOMwebBrowser/DICOMwebBrowser.py#L1020): onReloadAndTest is never connected to any widget (no reload/test button exists in setup()), and the evaluated string is built from the default argument, not from user input or server data. This is leftover boilerplate from the Slicer module template, not a concealed payload; it looks like a harmless mistake rather than deliberate behavior. It could still be replaced by a direct call to DICOMwebBrowserTest().runTest().
  ```
      def onReloadAndTest(self, moduleName="DICOMwebBrowser"):
        self.onReload()
        evalString = 'globals()["%s"].%sTest()' % (moduleName, moduleName)
        tester = eval(evalString)
        tester.runTest()
  ```
  Suggestion: Delete the dead onReloadAndTest method or replace eval with a direct instantiation of DICOMwebBrowserTest.
- **flash-lite** (minor, high confidence, quote verified) [`DICOMwebBrowser/DICOMwebBrowser.py:1020`](https://github.com/lassoan/SlicerDICOMwebBrowser/blob/01ee03ddf05c7ee08331636923e8180f8f16e5a4/DICOMwebBrowser/DICOMwebBrowser.py#L1020): 
  ```
      def onReloadAndTest(self, moduleName="DICOMwebBrowser"):
        self.onReload()
        evalString = 'globals()["%s"].%sTest()' % (moduleName, moduleName)
        tester = eval(evalString)
        tester.runTest()
  ```
  Suggestion: Replace eval() with direct module lookup or getattr() to avoid code evaluation of constructed strings.
- **haiku** (info, high confidence, quote verified) [`DICOMwebBrowser/DICOMwebBrowser.py:1022`](https://github.com/lassoan/SlicerDICOMwebBrowser/blob/01ee03ddf05c7ee08331636923e8180f8f16e5a4/DICOMwebBrowser/DICOMwebBrowser.py#L1022): The eval input is built only from the hard-coded default moduleName='DICOMwebBrowser' and is never fed by server data, user input, or files. It is the standard Slicer ScriptedLoadableModule reload-and-test pattern and looks like a harmless mistake, not concealed code. It is not reachable from normal use unless the developer calls onReloadAndTest.
  ```
      evalString = 'globals()["%s"].%sTest()' % (moduleName, moduleName)
        tester = eval(evalString)
  ```
  Suggestion: Replace eval with globals()[moduleName + 'Test']() or getattr to remove the eval pattern.


## Findings from some reviewers

### Bundled test depends on a live external server and can raise UnboundLocalError
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`DICOMwebBrowser/DICOMwebBrowser.py:1347`](https://github.com/lassoan/SlicerDICOMwebBrowser/blob/01ee03ddf05c7ee08331636923e8180f8f16e5a4/DICOMwebBrowser/DICOMwebBrowser.py#L1347): The test connects to whatever URL is stored in QSettings (line 1309) and asserts a volume node was loaded, so it fails or hangs on any machine without a reachable DICOMweb server; it also looks for a 'patientsTable' that this UI does not have and uses loadButton without initializing it, so it can raise UnboundLocalError instead of reporting a meaningful failure. WITH_GENERIC_TESTS is enabled in CMake, so this test is what CI would run.
  ```
                pushButtons = browserWindow.findChildren('QPushButton')
                for pushButton in pushButtons:
                  toolTip = pushButton.toolTip
                  if toolTip[16:20] == 'Load':
                    loadButton = pushButton
  ```
  Suggestion: Point the test at a stable public test server or a local mock, initialize loadButton = None, and drop the stale patientsTable logic.

### Cache checkbox is set to PartiallyChecked instead of Checked
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`DICOMwebBrowser/DICOMwebBrowser.py:201`](https://github.com/lassoan/SlicerDICOMwebBrowser/blob/01ee03ddf05c7ee08331636923e8180f8f16e5a4/DICOMwebBrowser/DICOMwebBrowser.py#L201): setCheckState expects a Qt.CheckState; True converts to 1 (PartiallyChecked), while useCacheFlag is initialized to True. The UI therefore shows an ambiguous state that does not match the actual caching behavior until the user toggles it.
  ```
      self.useCacheCeckBox.setCheckState(True)
      self.useCacheCeckBox.setTristate(False)
  ```
  Suggestion: Use self.useCacheCeckBox.setChecked(True).

### Error handler raises NameError because traceback is only imported in another function
minor; soundness; raised by deepseek, haiku
- **deepseek** (minor, high confidence, quote verified, other lines) [`DICOMwebBrowser/DICOMwebBrowser.py:610`](https://github.com/lassoan/SlicerDICOMwebBrowser/blob/01ee03ddf05c7ee08331636923e8180f8f16e5a4/DICOMwebBrowser/DICOMwebBrowser.py#L610): traceback is imported only locally inside studySelected (line 660), so it is not a module global. Any failure during download or loading (network error, missing DICOM plugin, etc.) makes the handler itself raise NameError, so the user gets no error dialog and the real cause is lost.
  ```
      except Exception as error:
        qt.QApplication.restoreOverrideCursor()
        slicer.util.errorDisplay("Data loading failed.", parent=self.browserWidget, detailedText=traceback.format_exc())
  ```
  Suggestion: Add `import traceback` at module level (or inside addSelectedToDownloadQueue).
- **haiku** (minor, high confidence, quote verified, other lines) [`DICOMwebBrowser/DICOMwebBrowser.py:610`](https://github.com/lassoan/SlicerDICOMwebBrowser/blob/01ee03ddf05c7ee08331636923e8180f8f16e5a4/DICOMwebBrowser/DICOMwebBrowser.py#L610): traceback is not imported at module level (imports at lines 3-12) or in this function, so when loading fails the handler raises NameError instead of showing the error dialog. The user sees an unhelpful exception and the original error is lost.
  ```
        except Exception as error:
          qt.QApplication.restoreOverrideCursor()
          slicer.util.errorDisplay("Data loading failed.", parent=self.browserWidget, detailedText=traceback.format_exc())
  ```
  Suggestion: Add 'import traceback' at the top of the module or in this function.

### Google bearer token sent to any URL containing 'googleapis.com'
minor; safety; raised by haiku
- **haiku** (minor, medium confidence, quote verified) [`DICOMwebBrowser/DICOMwebBrowser.py:564`](https://github.com/lassoan/SlicerDICOMwebBrowser/blob/01ee03ddf05c7ee08331636923e8180f8f16e5a4/DICOMwebBrowser/DICOMwebBrowser.py#L564): The gcloud access token is attached to every request to a URL that merely contains the substring 'googleapis.com', so a user-entered lookalike host (for example a non-Google domain whose path contains that string) would receive a live Google token. The match is substring-based rather than a hostname check. This requires the user to type a hostile URL.
  ```
        if "googleapis.com" in self.serverUrl:
          # Google Healthcare API
          headers["Authorization"] = f"Bearer {GoogleCloudPlatform().token()}"
  ```
  Suggestion: Parse the URL and compare the hostname against an allowlist (for example, healthcare.googleapis.com) before attaching the token.

### No tutorial, sample data or working automated test
minor; utility; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`README.md:11`](https://github.com/lassoan/SlicerDICOMwebBrowser/blob/01ee03ddf05c7ee08331636923e8180f8f16e5a4/README.md#L11): The README covers installation and basic usage and names a public test server, which is good, but there is no walkthrough, no sample dataset and no functioning test, so a new user has no reproducible way to confirm the module works against their own server or to check a regression.
  ```
  - Install DICOMwebBrowser extension in 3D Slicer
  - Open DICOMwebBrowser module
  - Set server URL, for example https://server.dcmjs.org/dcm4chee-arc/aets/DCM4CHEE/rs
  - Click Connect
  ```
  Suggestion: Add a short tutorial with the public dcmjs server and a test that runs against it or a mock.

### Saved server URL is never restored into the combo box
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`DICOMwebBrowser/DICOMwebBrowser.py:185`](https://github.com/lassoan/SlicerDICOMwebBrowser/blob/01ee03ddf05c7ee08331636923e8180f8f16e5a4/DICOMwebBrowser/DICOMwebBrowser.py#L185): currentText is a read-only Qt property; assigning to it does not set the editable text, so the previously used server URL (and the URL produced by the GCP store selector at line 447) is not shown to the user, who must retype it each session.
  ```
      self.serverUrlLineEdit.currentText = qt.QSettings().value('DICOMwebBrowser/ServerURL', '')
  ```
  Suggestion: Use self.serverUrlLineEdit.setCurrentText(...) or addItems([...]) instead.

### Server-supplied StudyInstanceUID used directly in cache file path
minor; soundness; raised by haiku
- **haiku** (minor, medium confidence, quote verified) [`DICOMwebBrowser/DICOMwebBrowser.py:628`](https://github.com/lassoan/SlicerDICOMwebBrowser/blob/01ee03ddf05c7ee08331636923e8180f8f16e5a4/DICOMwebBrowser/DICOMwebBrowser.py#L628): The UID comes from the remote server's JSON response and is not validated. A malicious or misconfigured server returning a UID containing path separators or '..' would make the module write JSON to a location outside ServerResponseCache, possibly overwriting an existing user file ending in .json. Exploitation needs a hostile server that the user chose to connect to, and the write is limited to a .json suffix.
  ```
        cacheFile = self.cachePath + self.selectedStudyInstanceUID + '.json'
  ```
  Suggestion: Hash the UID (as is done for the server-URL cache at line 551 and the series download folder at line 749) or validate that it contains only digits and dots.

### Post-download cleanup empties the whole download folder
info; soundness; raised by deepseek
- **deepseek** (info, medium confidence, quote verified) [`DICOMwebBrowser/DICOMwebBrowser.py:884`](https://github.com/lassoan/SlicerDICOMwebBrowser/blob/01ee03ddf05c7ee08331636923e8180f8f16e5a4/DICOMwebBrowser/DICOMwebBrowser.py#L884): The folder is <storagePath>/<md5(seriesUID)>/ created by the module itself (line 749), so this normally only removes files the module just wrote. If a user points the Storage Folder setting at a directory that already contains a subfolder with that exact hash name, its contents would be deleted; the risk is very low but a per-file delete of only the downloaded names would be safer.
  ```
              for f in os.listdir(downloadFolderPath):
                os.remove(os.path.join(downloadFolderPath, f))
              os.rmdir(downloadFolderPath)
  ```
  Suggestion: Delete only the files written in this run instead of everything in the directory.

### Unused SVG icons are not installed and cmake_minimum_required is very old
info; packaging; raised by deepseek
- **deepseek** (info, high confidence, quote verified) [`DICOMwebBrowser/CMakeLists.txt:9`](https://github.com/lassoan/SlicerDICOMwebBrowser/blob/01ee03ddf05c7ee08331636923e8180f8f16e5a4/DICOMwebBrowser/CMakeLists.txt#L9): All PNG icons referenced by resourcePath() in the module are installed, so the module loads; the three .svg files in Resources/Icons are unused and simply not installed, which is harmless. CMakeLists.txt line 1 still says cmake_minimum_required(VERSION 2.8.9), which is outdated but common in Slicer extensions and does not break the build.
  ```
  set(MODULE_PYTHON_RESOURCES
    Resources/Icons/downloadAndIndex.png
    Resources/Icons/downloadAndLoad.png
    Resources/Icons/DICOMwebBrowser.png
    Resources/Icons/stored.png
    Resources/Icons/download.png
  ```
  Suggestion: Optionally remove the unused SVGs and raise the CMake minimum version.

### catalog pins moving branch 'main' rather than a reviewed commit
info; packaging; raised by haiku; **quote not found in source**
- **haiku** (info, high confidence, quote file not found) [`(catalog entry)`](https://github.com/lassoan/SlicerDICOMwebBrowser/blob/01ee03ddf05c7ee08331636923e8180f8f16e5a4/(catalog entry)): The catalog entry tracks the 'main' branch, so the source that users receive can change without review. The reviewed commit 01ee03ddf05c7ee08331636923e8180f8f16e5a4 is not what the index builds. This is a policy note and not a defect in this extension.
  ```
    "scm_revision": "main",
  ```
  Suggestion: Consider pinning scm_revision to the reviewed commit, or accept that the entry tracks a maintained branch.

### gcloud discovery launches an interactive shell and uses the printed access token only against the user-chosen server
info; safety; raised by deepseek
- **deepseek** (info, medium confidence, quote verified) [`DICOMwebBrowser/DICOMwebBrowser.py:1136`](https://github.com/lassoan/SlicerDICOMwebBrowser/blob/01ee03ddf05c7ee08331636923e8180f8f16e5a4/DICOMwebBrowser/DICOMwebBrowser.py#L1136): Finding gcloud by running the user's login shell sources their rc files, which executes user configuration as a side effect of pressing “Select DICOM Store”; the token from `gcloud auth print-access-token` (line 1171) is sent only as a bearer header to the googleapis.com URL the user entered (line 566). No shell=True and no string interpolation into a shell, so no command injection; this is a documented, if heavy-handed, approach.
  ```
            process = slicer.util.launchConsoleProcess([shell, "-i", "-c", "which gcloud"])
            process.wait()
            for cmd_output in process.stdout.read().split('\n'):
              gcloudPath = cmd_output.strip()
              if gcloudPath.endswith('gcloud') and os.path.exists(gcloudPath):
  ```
  Suggestion: Prefer shutil.which plus a non-interactive shell, or let the user point at the gcloud binary.


## Reviewer summaries

### DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`): needs fixes
The extension does what it advertises: it talks only to the DICOMweb server the user types in, keeps a local response cache, and downloads into the Slicer DICOM database. No telemetry, no bundled binaries, no obfuscation; the flagged `eval` is dead template code with a hardcoded string. Two things should be fixed: `pip_install('dicomweb-client')` runs when the module is opened without asking in the not-installed path, and the "Remove from disk" context action deletes a series from the user's local DICOM database with no confirmation, even for series the module did not download. Several ordinary bugs (NameError in an error handler, ineffective `currentText` assignment, broken test) are minor.
Not checked: Could not resolve the catalog scm_revision 'main' or the stated commit 01ee03ddf05c7ee08331636923e8180f8f16e5a4 (no network access); the review covers the file contents provided for that commit.; Could not inspect dicomweb-client's declared requirements, so whether pip_install can upgrade or downgrade Slicer-bundled packages (requests, pydicom, numpy) is unverified.; Could not run the module, its test, or the extension build; no Slicer installation available.; Did not inspect the binary files (DICOMwebBrowser.png, Docs/Screenshot01.png, Docs/DICOMwebBrowser.xcf, icon PNGs) beyond their sizes.; Could not check CI results, catalog schema validation, or the extension's git history/maintenance activity.
Questions for the author: Should 'Remove from disk' ask for confirmation before calling slicer.dicomDatabase.removeSeries, given that the series may have been imported from another source?; Can the dicomweb-client install be gated behind a confirmation dialog in the ModuleNotFoundError path, and does it risk replacing Slicer-bundled requests/pydicom/numpy?; Is the onReloadAndTest/eval method still needed, or can it be removed as leftover template code?

### Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`): no concerns
The DICOMwebBrowser extension is well-structured, follows 3D Slicer conventions, provides robust DICOMweb browsing and retrieval capabilities, and meets all safety, packaging, and distribution standards. A minor eval() usage is present in the module reload/test helper, which is harmless and standard boilerplate in older Slicer scripted modules. Recommend merge.
Not checked: All 9 icon files and binary assets under Docs/

### Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`): minor issues
I found no blocking issues in the files reviewed. The eval flagged by the automatic check is a developer self-test hook fed only by a constant module name. Downloaded file names are MD5-hashed, so there is no traversal through DICOM content. The main concerns are minor: dicomweb-client is pip-installed without confirmation when missing, study and series UIDs from the server are used directly in cache file paths, and a NameError in an error handler. The catalog pins the moving branch 'main' rather than a commit. Licensing is the Slicer BSD-style license, which permits distribution. I could only read the provided files, so the full repository history and CI results were not checked.
Not checked: Repository history and commits after 01ee03d, and whether 'main' currently matches the reviewed commit.; Icon and screenshot binaries (only file names and sizes were visible).; Behaviour of the Slicer DICOM database and ctk indexer APIs and the Slicer version targeted.; Runtime behaviour, tests, and CI results; nothing was executed.; Whether the dicomweb-client transitive dependencies would change any Slicer-bundled packages.
Questions for the author: Should dicomweb-client installation ask for user confirmation when the package is missing?; Should the Google token be sent only to a verified Google hostname?; Can cache filenames use a hashed UID to match the other cache paths?

