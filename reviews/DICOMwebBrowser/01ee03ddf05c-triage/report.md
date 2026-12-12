# AI review: DICOMwebBrowser

> **AI-generated review, not yet checked by a maintainer.** Several AI models (listed below) read this extension's source as text; nothing was run. Findings can be wrong. Quotes were checked automatically against the source; anything marked *unverified* may be invented. A Slicer maintainer's verdict, when there is one, is shown on the dashboard.

- Source: https://github.com/lassoan/SlicerDICOMwebBrowser at commit `01ee03ddf05c7ee08331636923e8180f8f16e5a4`
- Context: Extensions Index catalog entry
- Panel: triage (Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`), Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`), DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`))
- Reviewed 2026-12-12T12:15:15Z; cost $0.03

## Overall

| Criterion | deepseek | flash-lite | haiku |
|---|---|---|---|
| safety | concern | ok | concern |
| environment | concern | ok | concern |
| packaging | ok | ok | ok |
| license | ok | ok | ok |
| soundness | concern | ok | concern |
| utility | ok | ok | minor |
| **overall** | needs fixes | no concerns | needs fixes |

## What each reviewer says the extension does

- **deepseek**: DICOMwebBrowser lets a Slicer user connect to a DICOMweb (QIDO-RS/WADO-RS) server, browse studies and series, and download selected series into the local Slicer DICOM database and/or load them into the scene. It targets researchers and clinicians who retrieve imaging from DICOMweb archives such as dcm4chee, Google Cloud Healthcare, or Kheops.
- **flash-lite**: DICOMwebBrowser is a 3D Slicer extension that enables users to browse and retrieve medical imaging datasets from DICOMweb servers into 3D Slicer's local database and scene.
- **haiku**: Lets users browse and download DICOM studies and series from DICOMweb servers (including Google Cloud Healthcare and Kheops) into the local Slicer DICOM database, with an optional load into the scene. It is a single scripted module for Slicer users doing medical imaging informatics work.

## Disagreements (start here)

### D1. Google Cloud access token is attached based on a substring match of the user-entered URL
partial; category safety; raised by deepseek, haiku; outcome after cross-examination: **not re-checked**
- **deepseek** (major, high confidence, quote verified) [`DICOMwebBrowser/DICOMwebBrowser.py:564`](https://github.com/lassoan/SlicerDICOMwebBrowser/blob/01ee03ddf05c7ee08331636923e8180f8f16e5a4/DICOMwebBrowser/DICOMwebBrowser.py#L564): The decision to send a live GCP OAuth access token (obtained from `gcloud auth print-access-token`) is made by testing whether the string 'googleapis.com' occurs anywhere in the URL the user typed. A URL such as https://attacker.example/collect?googleapis.com or https://googleapis.com.attacker.example/rs passes the test, and the bearer token is then sent to that host, exposing the user's Google Cloud credentials. The same substring pattern is used for the Kheops token path (line 567).
  ```
    if "googleapis.com" in self.serverUrl:
      # Google Healthcare API
      headers["Authorization"] = f"Bearer {GoogleCloudPlatform().token()}"
  ```
  Suggestion: Parse the URL and compare the host name exactly (e.g. url.host().endswith('.googleapis.com') on a QUrl/urllib parse), and only attach the token when the scheme is https and the host matches the expected Google Healthcare endpoint.
- **haiku** (minor, medium confidence, quote verified) [`DICOMwebBrowser/DICOMwebBrowser.py:564`](https://github.com/lassoan/SlicerDICOMwebBrowser/blob/01ee03ddf05c7ee08331636923e8180f8f16e5a4/DICOMwebBrowser/DICOMwebBrowser.py#L564): The gcloud access token is added as a Bearer header whenever the substring 'googleapis.com' appears anywhere in the user-typed server URL. A URL such as https://attacker.example/googleapis.com/... would receive the user's Google Cloud token. The check is not anchored to the host name. The same loose matching applies to 'kheops'. Exposure requires the user to enter a crafted URL.
  ```
        if "googleapis.com" in self.serverUrl:
          # Google Healthcare API
          headers["Authorization"] = f"Bearer {GoogleCloudPlatform().token()}"
  ```
  Suggestion: Parse the URL with qt.QUrl and compare the host exactly (or host suffix '.googleapis.com') before attaching the token.

### D2. NameError in error handler: traceback not imported at module level
partial; category soundness; raised by deepseek, haiku; outcome after cross-examination: **not re-checked**
- **deepseek** (minor, high confidence, quote verified, other lines) [`DICOMwebBrowser/DICOMwebBrowser.py:610`](https://github.com/lassoan/SlicerDICOMwebBrowser/blob/01ee03ddf05c7ee08331636923e8180f8f16e5a4/DICOMwebBrowser/DICOMwebBrowser.py#L610): `traceback` is only imported inside the except block of studySelected (line 660), so it is not a module-level name. Any failure during download or loading (network error, DICOMUtils failure) raises NameError inside the handler; the user gets no error dialog and only a console traceback, so the failure is effectively swallowed.
  ```
    except Exception as error:
      qt.QApplication.restoreOverrideCursor()
      slicer.util.errorDisplay("Data loading failed.", parent=self.browserWidget, detailedText=traceback.format_exc())
  ```
  Suggestion: Add `import traceback` at module level (or inside this handler) and keep the errorDisplay call.
- **haiku** (major, high confidence, quote verified, other lines) [`DICOMwebBrowser/DICOMwebBrowser.py:610`](https://github.com/lassoan/SlicerDICOMwebBrowser/blob/01ee03ddf05c7ee08331636923e8180f8f16e5a4/DICOMwebBrowser/DICOMwebBrowser.py#L610): In addSelectedToDownloadQueue, the except branch calls traceback.format_exc(). The module-level imports (lines 3-12) do not include traceback, and it is only imported locally in studySelected (line 660) and runTest (line 1297). Any download or load failure therefore raises NameError inside the handler, so the user never sees the intended 'Data loading failed' dialog and the widget is left in a partial state (studiesTableWidget and serverUrlLineEdit stay disabled).
  ```
      except Exception as error:
        qt.QApplication.restoreOverrideCursor()
        slicer.util.errorDisplay("Data loading failed.", parent=self.browserWidget, detailedText=traceback.format_exc())
  ```
  Suggestion: Add 'import traceback' at module level, or use slicer.util.errorDisplay with traceback imported in the function. Also restore the disabled widgets in a finally block.

### D3. Server-supplied StudyInstanceUID is concatenated into a cache file path (path traversal write)
partial; category safety; raised by deepseek, haiku; outcome after cross-examination: **not re-checked**
- **deepseek** (major, medium confidence, quote verified) [`DICOMwebBrowser/DICOMwebBrowser.py:626`](https://github.com/lassoan/SlicerDICOMwebBrowser/blob/01ee03ddf05c7ee08331636923e8180f8f16e5a4/DICOMwebBrowser/DICOMwebBrowser.py#L626): The study UID comes from the DICOMweb server's QIDO-RS JSON response and is used verbatim as a filename; later `with open(cacheFile, 'w') as f: json.dump(series, f)` writes attacker-influenced JSON to that path. A malicious or compromised server returning a StudyInstanceUID such as '../../../../home/user/.config/something' causes the extension to create/overwrite a .json file outside the cache directory with content the server controls. Series downloads are hashed (line 749) but the study cache is not.
  ```
      self.selectedStudyInstanceUID = self.studyInstanceUIDWidgets[row].text()
      self.selectedStudyRow = row
      cacheFile = self.cachePath + self.selectedStudyInstanceUID + '.json'
  ```
  Suggestion: Validate the UID (digits and dots only) or hash it before using it as a file name, as is already done for series UIDs.
- **haiku** (major, medium confidence, quote partly verified) [`DICOMwebBrowser/DICOMwebBrowser.py:628`](https://github.com/lassoan/SlicerDICOMwebBrowser/blob/01ee03ddf05c7ee08331636923e8180f8f16e5a4/DICOMwebBrowser/DICOMwebBrowser.py#L628): studySelected takes the StudyInstanceUID from the server's response and concatenates it into a file path, then writes JSON to it. A malicious or compromised DICOMweb server returning a UID containing '../' or path separators could make the browser write a .json file outside the cache folder, with the user's OS permissions. Impact is limited because the file content is a JSON series list and the name ends in .json, but the path is not validated. The connectToServer cache uses an md5 hash and is not affected.
  ```
      cacheFile = self.cachePath + self.selectedStudyInstanceUID + '.json'
  ...
            with open(cacheFile, 'w') as f:
              json.dump(series, f)
  ```
  Suggestion: Hash the study UID for the cache filename (as connectToServer does with hashlib.md5), or validate that the UID matches DICOM UID syntax (digits and dots only).

### D4. dicomweb-client is pip-installed into Slicer's shared Python, unpinned and without confirmation when missing
partial; category environment; raised by deepseek, haiku; outcome after cross-examination: **not re-checked**
- **deepseek** (major, high confidence, quote verified) [`DICOMwebBrowser/DICOMwebBrowser.py:112`](https://github.com/lassoan/SlicerDICOMwebBrowser/blob/01ee03ddf05c7ee08331636923e8180f8f16e5a4/DICOMwebBrowser/DICOMwebBrowser.py#L112): When dicomweb-client is not installed, opening the module immediately runs pip_install with only a progress dialog and no confirmation (the confirmOkCancelDisplay at line 107 is only reached in the version-too-old branch). The requirement is a lower bound only, so pip may also upgrade Slicer-bundled packages that dicomweb-client depends on (requests, pydicom, requests-auth), changing the environment for every other module and extension in that Slicer installation. The install also happens on the GUI thread.
  ```
      except ModuleNotFoundError:
        needInstall = True
  
      if needInstall:
        # pythonweb-client 0.50 was broken (https://github.com/MGHComputationalPathology/dicomweb-client/issues/41)
        progressDialog = slicer.util.createProgressDialog(labelText='Upgrading dicomweb-client. This may take a minute...', maximum=0)
  ```
  Suggestion: Ask for explicit confirmation in both branches (missing and outdated), and install with a version range that does not replace Slicer-bundled packages (or document the dependency and let the user install it), ideally via the extension's declared dependencies rather than at widget setup.
- **haiku** (major, medium confidence, quote verified) [`DICOMwebBrowser/DICOMwebBrowser.py:112`](https://github.com/lassoan/SlicerDICOMwebBrowser/blob/01ee03ddf05c7ee08331636923e8180f8f16e5a4/DICOMwebBrowser/DICOMwebBrowser.py#L112): When dicomweb_client is missing, setup() calls slicer.util.pip_install with no prompt. This happens when the module is first opened, and it modifies the shared Slicer Python environment. The confirmation dialog only appears for the upgrade case. Dependencies of dicomweb-client are not inspected, so their possible effect on bundled packages is unverified.
  ```
      except ModuleNotFoundError:
        needInstall = True
  
        if needInstall:
          # pythonweb-client 0.50 was broken (https://github.com/MGHComputationalPathology/dicomweb-client/issues/41)
          progressDialog = slicer.util.createProgressDialog(labelText='Upgrading dicomweb-client. This may take a minute...', maximum=0)
  ```
  Suggestion: Ask the user for confirmation before the first install, as is already done for the upgrade path. Document which dependencies get installed.

### D5. Rating of safety
rating dispute; category safety; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by majority: concern (2 of 3)**
Ratings: deepseek concern, flash-lite ok, haiku concern

### D6. Rating of environment
rating dispute; category environment; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by majority: concern (2 of 3)**
Ratings: deepseek concern, flash-lite ok, haiku concern

### D7. Rating of soundness
rating dispute; category soundness; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by majority: concern (2 of 3)**
Ratings: deepseek concern, flash-lite ok, haiku concern


## Findings from some reviewers

### Bare except in setTableCellTextFromDICOM hides all errors
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified, other lines) [`DICOMwebBrowser/DICOMwebBrowser.py:925`](https://github.com/lassoan/SlicerDICOMwebBrowser/blob/01ee03ddf05c7ee08331636923e8180f8f16e5a4/DICOMwebBrowser/DICOMwebBrowser.py#L925): A bare `except:` catches every exception, including programming errors and KeyboardInterrupt, and silently renders an empty cell. Malformed server responses therefore look like missing tags instead of being reported.
  ```
      except:
        # tag not found
        values = None
        value = ''
  ```
  Suggestion: Catch KeyError/TypeError explicitly and log unexpected exceptions.

### Context-menu delete actions are created but never shown to the user
minor; soundness; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`DICOMwebBrowser/DICOMwebBrowser.py:362`](https://github.com/lassoan/SlicerDICOMwebBrowser/blob/01ee03ddf05c7ee08331636923e8180f8f16e5a4/DICOMwebBrowser/DICOMwebBrowser.py#L362): The policy is set to CustomContextMenu (2) but no customContextMenuRequested handler or QMenu is ever connected, so 'Remove from disk' and 'Remove from remote server' are unreachable dead code. If they are later wired up, note that onRemoveSeriesFromLocalDatabaseContextMenuTriggered (lines 458-463) calls slicer.dicomDatabase.removeSeries without any confirmation, unlike the remote delete which does confirm.
  ```
    self.seriesTableWidget.setContextMenuPolicy(2)
    self.removeSeriesFromLocalDatabaseAction = qt.QAction("Remove from disk", self.seriesTableWidget)
    self.seriesTableWidget.addAction(self.removeSeriesFromLocalDatabaseAction)
  ```
  Suggestion: Either connect customContextMenuRequested to a QMenu containing the two actions, or remove the unused actions; add a confirmation before deleting series from the local database.

### Downloads and indexing run on the GUI thread
minor; soundness; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified, other lines) [`DICOMwebBrowser/DICOMwebBrowser.py:118`](https://github.com/lassoan/SlicerDICOMwebBrowser/blob/01ee03ddf05c7ee08331636923e8180f8f16e5a4/DICOMwebBrowser/DICOMwebBrowser.py#L118): The whole download loop, pydicom file writing and ctkDICOMIndexer.addDirectory/waitForImportFinished run in the button handler with manual processEvents calls. Large series freeze the UI, and re-entrant event processing during the loop can trigger other slots (selection changes, cancel) while state is mid-update.
  ```
            slicer.app.processEvents()
  
            sopInstanceUid = retrievedInstance.SOPInstanceUID
            fileName = downloadFolderPath + hashlib.md5(sopInstanceUid.encode()).hexdigest() + '.dcm'
  ```
  Suggestion: Move the download/index work to a worker thread or a CLI node with progress reporting, as other Slicer download modules do.

### GCP selector dialog raises an uncaught RuntimeError when gcloud is missing
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`DICOMwebBrowser/DICOMwebBrowser.py:1036`](https://github.com/lassoan/SlicerDICOMwebBrowser/blob/01ee03ddf05c7ee08331636923e8180f8f16e5a4/DICOMwebBrowser/DICOMwebBrowser.py#L1036): GoogleCloudPlatform.findgcloud raises RuntimeError('Unable to locate gcloud, please install the Google Cloud SDK') when the SDK is absent; this is raised from the dialog constructor called by onSelectDICOMStoreButton (line 432) with no try/except, so clicking 'Select DICOM Store' produces a Python error in the console instead of a user-facing message.
  ```
      self.gcp = GoogleCloudPlatform()
      self.open()
  ```
  Suggestion: Catch the RuntimeError in onSelectDICOMStoreButton and show it with slicer.util.errorDisplay.

### Series removal from local database has no confirmation; remote deletion has a fragile flow
minor; soundness; raised by haiku
- **haiku** (minor, medium confidence, quote verified) [`DICOMwebBrowser/DICOMwebBrowser.py:459`](https://github.com/lassoan/SlicerDICOMwebBrowser/blob/01ee03ddf05c7ee08331636923e8180f8f16e5a4/DICOMwebBrowser/DICOMwebBrowser.py#L459): onRemoveSeriesFromLocalDatabaseContextMenuTriggered deletes local DICOM data without confirmation, unlike the remote delete. Also, the remote-delete path toggles useCacheFlag without try/finally, so an exception from delete_series leaves the flag wrong for the session.
  ```
      for uid in self.seriesInstanceUIDWidgets:
        if uid.isSelected():
          seriesInstanceUID = uid.text()
          slicer.dicomDatabase.removeSeries(seriesInstanceUID)
  ```
  Suggestion: Ask for confirmation before removing local data, and wrap the remote delete in try/finally.

### Storage path is derived from a possibly empty DICOM database directory and created in the widget constructor
minor; soundness; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`DICOMwebBrowser/DICOMwebBrowser.py:76`](https://github.com/lassoan/SlicerDICOMwebBrowser/blob/01ee03ddf05c7ee08331636923e8180f8f16e5a4/DICOMwebBrowser/DICOMwebBrowser.py#L76): If no DICOM database directory is configured (databaseDirectory is an empty string), storagePath becomes '/DICOMwebLocal/' and os.makedirs raises PermissionError inside the widget constructor, so the module panel fails to open. Directory creation also happens before setup() and is not guarded by try/except.
  ```
      databaseDirectory = slicer.dicomDatabase.databaseDirectory
      self.storagePath = databaseDirectory + "/DICOMwebLocal/"
      if not os.path.exists(self.storagePath):
        os.makedirs(self.storagePath)
  ```
  Suggestion: Fall back to a temporary/user directory when databaseDirectory is empty and wrap the makedirs calls in error handling that reports to the user.

### Test relies on a live server and fragile UI lookups
minor; utility; raised by haiku
- **haiku** (minor, medium confidence, quote verified) [`DICOMwebBrowser/DICOMwebBrowser.py:1348`](https://github.com/lassoan/SlicerDICOMwebBrowser/blob/01ee03ddf05c7ee08331636923e8180f8f16e5a4/DICOMwebBrowser/DICOMwebBrowser.py#L1348): The generic test connects to a random public server and identifies the Load button by slicing the tooltip string (toolTip[16:20]). If the button is not found, loadButton is undefined and raises NameError (line 1353). The test cannot run offline.
  ```
                for pushButton in pushButtons:
                  toolTip = pushButton.toolTip
                  if toolTip[16:20] == 'Load':
                    loadButton = pushButton
  ```
  Suggestion: Give the button an objectName and look it up by that name; initialise loadButton = None before the loop.

### ComboBox currentText is assigned as a property instead of setCurrentText
info; soundness; raised by deepseek
- **deepseek** (info, low confidence, quote verified) [`DICOMwebBrowser/DICOMwebBrowser.py:185`](https://github.com/lassoan/SlicerDICOMwebBrowser/blob/01ee03ddf05c7ee08331636923e8180f8f16e5a4/DICOMwebBrowser/DICOMwebBrowser.py#L185): currentText is a read-only Qt property; depending on the PythonQt version the assignment is ignored or raises, in which case the remembered server URL is not restored (or setup fails). I could not run Slicer to confirm which behaviour applies here.
  ```
      self.serverUrlLineEdit.currentText = qt.QSettings().value('DICOMwebBrowser/ServerURL', '')
  ```
  Suggestion: Use self.serverUrlLineEdit.setCurrentText(...) (and the same at line 447).

### Copy-paste: series selection model points at the studies table
info; soundness; raised by deepseek
- **deepseek** (info, high confidence, quote verified) [`DICOMwebBrowser/DICOMwebBrowser.py:279`](https://github.com/lassoan/SlicerDICOMwebBrowser/blob/01ee03ddf05c7ee08331636923e8180f8f16e5a4/DICOMwebBrowser/DICOMwebBrowser.py#L279): The attribute is unused, but if it is ever used it refers to the wrong table's selection model.
  ```
      self.seriesTreeSelectionModel = self.studiesTableWidget.selectionModel()
  ```
  Suggestion: Use self.seriesTableWidget.selectionModel() or delete the line.

### Global logging configuration for dicomweb_client on every connect
info; environment; raised by deepseek
- **deepseek** (info, medium confidence, quote verified) [`DICOMwebBrowser/DICOMwebBrowser.py:555`](https://github.com/lassoan/SlicerDICOMwebBrowser/blob/01ee03ddf05c7ee08331636923e8180f8f16e5a4/DICOMwebBrowser/DICOMwebBrowser.py#L555): Each Connect click reconfigures the dicomweb_client logger globally for the process, which can change log verbosity for other code using that library; it is not restored on cleanup.
  ```
    import dicomweb_client.log
    dicomweb_client.log.configure_logging(2)
  ```
  Suggestion: Configure logging once, at debug level only when the user asks for it.

### Interactive shell is launched to locate gcloud
info; safety; raised by deepseek
- **deepseek** (info, medium confidence, quote verified) [`DICOMwebBrowser/DICOMwebBrowser.py:1136`](https://github.com/lassoan/SlicerDICOMwebBrowser/blob/01ee03ddf05c7ee08331636923e8180f8f16e5a4/DICOMwebBrowser/DICOMwebBrowser.py#L1136): Running the user's shell interactively executes their rc files (and any startup output) as a side effect of clicking 'Select DICOM Store'. It is not malicious, but it is an unexpected side effect and the fixed command is safe only because no user input is interpolated.
  ```
          process = slicer.util.launchConsoleProcess([shell, "-i", "-c", "which gcloud"])
          process.wait()
          for cmd_output in process.stdout.read().split('\n'):
  ```
  Suggestion: Prefer shutil.which with an explicit list of known SDK paths, or ask the user to point at the gcloud binary.

### Module dependency declaration
info; utility; raised by flash-lite
- **flash-lite** (info, high confidence, quote verified) [`DICOMwebBrowser/DICOMwebBrowser.py:46`](https://github.com/lassoan/SlicerDICOMwebBrowser/blob/01ee03ddf05c7ee08331636923e8180f8f16e5a4/DICOMwebBrowser/DICOMwebBrowser.py#L46): The module states a dependency on the DICOM module, but the catalog entry specifies `"build_dependencies": []` and does not list DICOM in `build_dependencies` (or EXTENSION_DEPENDS). While DICOM is built into Slicer core, standard extensions usually declare build dependencies / extension dependencies correctly if needed. However, since DICOM is part of Slicer core, this is a minor utility/packaging detail rather than a blocking issue.
  ```
      self.parent.dependencies = ["DICOM"]
  ```
  Suggestion: Ensure build dependencies match module dependencies if required by packaging scripts.

### README lacks clinical-use and data-handling notes
info; utility; raised by haiku
- **haiku** (info, high confidence, quote verified) [`README.md:5`](https://github.com/lassoan/SlicerDICOMwebBrowser/blob/01ee03ddf05c7ee08331636923e8180f8f16e5a4/README.md#L5): The README and Slicer license state the software is research-only and not for clinical use, but the README does not say so for users. It also does not say that downloaded data is stored in the Slicer DICOM database and cached on disk.
  ```
  DICOMwebBrowser is [3D Slicer](http://slicer.org/) extension for browsing and downloading medical imaging collections from DICOMweb databases.
  ```
  Suggestion: Add a short research-use disclaimer and a note on local storage and cache locations.


## Reviewer summaries

### DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`): needs fixes
A useful, well-known extension with a permissive Slicer license and a mechanically valid catalog entry. The main problems are environment/safety: it pip-installs dicomweb-client into Slicer's shared Python (without confirmation when the package is simply missing, and with no pinning, so Slicer-bundled requests/pydicom can be replaced), it decides to attach a Google Cloud access token by substring-matching the user-entered URL ("googleapis.com" in url), and it builds a cache file path directly from a server-supplied StudyInstanceUID (path traversal). Several ordinary bugs (undefined `traceback` in an exception handler, unreachable context-menu delete actions, storage path derived from a possibly empty DICOM database directory).
Not checked: Could not resolve the source repository or the commit 01ee03dd (no network access); the catalog entry pins scm_revision 'main', so the reviewed code is the snapshot provided, not a verified commit.; Could not verify the license/provenance of the PNG/SVG icons in DICOMwebBrowser/Resources/Icons (the .svg files were not read in full) or of Docs/Screenshot01.png.; Could not verify dicomweb-client's own dependency metadata (which Slicer-bundled packages pip would upgrade) or its license text from the package itself.; Could not run Slicer to confirm PythonQt behaviour for read-only property assignment (currentText) or to execute the module's test.; Could not check CI/build results for this extension on the Slicer build farm.
Questions for the author: Why is dicomweb-client installed at module setup rather than declared as an extension dependency, and can the install be made opt-in with a version range that does not replace Slicer-bundled requests/pydicom?; Can the Google Cloud token be gated on an exact host match instead of a substring test on the URL?; Can the study cache filename be hashed or validated like the series download folders already are?

### Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`): no concerns
DICOMwebBrowser is a well-structured and implemented 3D Slicer extension for browsing and downloading datasets from DICOMweb servers. Code inspection reveals no security, licensing, packaging, or environmental concerns. All requirements are fully met. 🟢 Recommend merge
Not checked: Execution of the module UI or live DICOMweb servers in 3D Slicer runtime.

### Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`): needs fixes
Reviewed the catalog entry, CMakeLists, the full module source (DICOMwebBrowser.py), README and License.txt, all supplied in the prompt. No malicious or telemetry code was seen; data only goes to servers the user configures, and deletion from a remote server is confirmed. Issues: a NameError bug in the error path (traceback is not imported at module level), an unconfirmed pip install of dicomweb-client at setup, a cache filename built directly from a server-supplied UID, and a loose substring test that sends a gcloud token to any URL containing "googleapis.com". License (Slicer BSD-style) permits distribution. Needs fixes before wide release.
Not checked: The source at the pinned commit was not fetched. 'main' is a moving branch, and the review covers only the files supplied in the prompt.; Dependencies of dicomweb-client (and whether they downgrade Slicer-bundled packages) were not inspected.; The other three icons in Resources/Icons (9 files listed, 6 referenced) were not inspected.; Runtime behaviour, the CI build, and the test results were not available; nothing was executed.; The external Google Cloud and Kheops API behaviour was not checked.
Questions for the author: Why is traceback not imported at module level when addSelectedToDownloadQueue uses it in its error handler?; Should dicomweb-client installation on first use ask for user confirmation, as the upgrade path does?; Can the study and series caches use hashed filenames instead of raw server-supplied UIDs?

