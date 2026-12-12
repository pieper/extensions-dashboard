# AI review: PerkTutor

> **AI-generated review, not yet checked by a maintainer.** Several AI models (listed below) read this extension's source as text; nothing was run. Findings can be wrong. Quotes were checked automatically against the source; anything marked *unverified* may be invented. A Slicer maintainer's verdict, when there is one, is shown on the dashboard.

- Source: https://github.com/PerkTutor/PerkTutor.git at commit `b2489393d5454b2ba4e101f2712993887d909931`
- Context: Extensions Index catalog entry
- Panel: triage (Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`), Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`), DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`))
- Reviewed 2026-12-04T11:28:04Z; cost $0.09

## Overall

| Criterion | deepseek | flash-lite | haiku |
|---|---|---|---|
| safety | concern | ok | concern |
| environment | blocking | ok | concern |
| packaging | concern | ok | minor |
| license | blocking | ok | blocking |
| soundness | minor | ok | concern |
| utility | minor | ok | minor |
| **overall** | needs fixes | no concerns | needs fixes |

## What each reviewer says the extension does

- **deepseek**: PerkTutor is a training/assessment extension for needle interventions: it records tracked tool transforms (TransformRecorder), computes performance metrics from Python metric scripts (PerkEvaluator, PythonMetricsCalculator), segments workflow steps (WorkflowSegmentation), scores operator skill (SkillAssessment), and can upload/download training sessions to a CouchDB/FTP server (PerkTutorCouchDB). It targets simulation-education researchers and trainees using tracked ultrasound/needle setups.
- **flash-lite**: PerkTutor is a 3D Slicer extension providing training modules for needle interventions, transform recording, evaluation, metric calculation, skill assessment, workflow segmentation, and database integration.
- **haiku**: PerkTutor is a set of 3D Slicer modules for training needle interventions and analysing operator performance (transform recording, performance metrics, workflow segmentation, skill assessment, and a CouchDB/FTP data-sharing module). It is aimed at Perk Lab researchers and trainees who record and review procedures.

## Disagreements (start here)

### D1. No license file in the repository
single; category license; raised by haiku; outcome after cross-examination: **not re-checked**
- **haiku** (blocking, medium confidence, quote verified, other file) [`PerkEvaluator/qSlicerMetricScriptReader.cxx:7`](https://github.com/PerkTutor/PerkTutor/blob/b2489393d5454b2ba4e101f2712993887d909931/PerkEvaluator/qSlicerMetricScriptReader.cxx#L7): The repository root lists no LICENSE, COPYRIGHT.txt, or equivalent. Source files cite 'See COPYRIGHT.txt' (e.g. PerkEvaluator/qSlicerPerkEvaluatorModule.cxx line 7) and Apache-style 'limitations under the License' text, but no terms are provided. Without explicit terms, the extension and its bundled test data cannot be confirmed as distributable.
  ```
  See COPYRIGHT.txt
     or http://www.slicer.org/copyright/copyright.txt for details.
  ```
  Suggestion: Add a LICENSE file at the repository root with explicit terms covering the code and the bundled Data/ test files. Reference it from the source headers.

### D2. No license file: distribution permission is not granted
single; category license; raised by deepseek; outcome after cross-examination: **not re-checked**
- **deepseek** (blocking, high confidence, quote verified) [`README.md:1`](https://github.com/PerkTutor/PerkTutor/blob/b2489393d5454b2ba4e101f2712993887d909931/README.md#L1): A case-insensitive search for LICENSE/COPYING/NOTICE across the repository returns no file, and the root README contains only the project name. The only license text present is the Slicer/Kitware boilerplate header in the C++ sources ('See COPYRIGHT.txt or http://www.slicer.org/copyright/copyright.txt'), which refers to Slicer's own license and does not grant rights to redistribute this extension. Without terms, the index cannot establish permission to distribute the extension or the bundled PythonMetrics submodule and test data.
  ```
  PerkTutor
  =========
  ```
  Suggestion: Add a LICENSE file at the repository root (any OSI-approved or otherwise permissive license) and state the license of the PythonMetrics submodule and of the bundled sample data.

### D3. couchdb package installed with pip at module import (Slicer startup)
partial; category environment; raised by deepseek, haiku; outcome after cross-examination: **not re-checked**
- **deepseek** (blocking, high confidence, quote verified) [`PerkTutorCouchDB/PerkTutorCouchDB.py:13`](https://github.com/PerkTutor/PerkTutor/blob/b2489393d5454b2ba4e101f2712993887d909931/PerkTutorCouchDB/PerkTutorCouchDB.py#L13): This code is at module top level, so it executes when Slicer imports the scripted module during startup module discovery, not when the user opens the module. Every user who installs PerkTutor therefore gets a PyPI package (and its dependency tree) written into Slicer's shared Python environment without being asked, which can break Slicer or other extensions. The policy explicitly requires changes for package installation at import/startup or without user confirmation.
  ```
  try:
    import couchdb
  except ImportError:
    slicer.util.pip_install('couchdb')
    import couchdb
  ```
  Suggestion: Move the import into the logic/widget code, and if the package is really needed, prompt the user (slicer.util.pip_install inside a try/except with a confirmation dialog and progress) or document it as a manual prerequisite.
- **haiku** (major, high confidence, quote verified) [`PerkTutorCouchDB/PerkTutorCouchDB.py:13`](https://github.com/PerkTutor/PerkTutor/blob/b2489393d5454b2ba4e101f2712993887d909931/PerkTutorCouchDB/PerkTutorCouchDB.py#L13): The scripted module runs slicer.util.pip_install('couchdb') at import, which happens when Slicer starts and loads the module list. It installs into Slicer's shared Python environment for every user, including those who never open this module, and without asking. Slicer's standard is to prompt the user or install lazily from within the module.
  ```
  try:
    import couchdb
  except ImportError:
    slicer.util.pip_install('couchdb')
  ```
  Suggestion: Move the import and install into the widget setup, behind a user confirmation, or into a function that is called only when the module is used.

### D4. Database password stored in plain text and sent over unencrypted HTTP
partial; category safety; raised by deepseek, haiku; outcome after cross-examination: **not re-checked**
- **deepseek** (major, medium confidence, quote verified) [`PerkTutorCouchDB/PerkTutorCouchDB.py:264`](https://github.com/PerkTutor/PerkTutor/blob/b2489393d5454b2ba4e101f2712993887d909931/PerkTutorCouchDB/PerkTutorCouchDB.py#L264): The CouchDB password is persisted unencrypted in Slicer's user settings (an .ini file readable by other local users/processes) and then embedded in a URL: `fullRemoteAddress = username + ":" + password + "@" + address` (line 274), which is written into the replicator documents as `"http://" + remoteAddress + "/" + self.database.name` (lines 403, 408). Credentials and the uploaded session data (user/study/trial IDs, scene files) therefore travel over plain HTTP with no TLS option, and the password is also stored in the CouchDB _replicator database.
  ```
  settings.setValue( self.moduleName + "/DatabasePassword", self.databasePasswordLineEdit.text )
      settings.setValue( self.moduleName + "/DatabaseAddress", self.databaseAddressLineEdit.text )
  ```
  Suggestion: Do not persist the password in plain settings (prompt per session or use a keyring), support https:// addresses, and avoid embedding credentials in URLs written to the replicator database.
- **haiku** (major, high confidence, quote verified) [`PerkTutorCouchDB/PerkTutorCouchDB.py:264`](https://github.com/PerkTutor/PerkTutor/blob/b2489393d5454b2ba4e101f2712993887d909931/PerkTutorCouchDB/PerkTutorCouchDB.py#L264): The remote DB password is saved in QSettings without encryption and then concatenated into a URL with the 'http://' scheme. Credentials are therefore sent in cleartext over the network. The URL is also written to the local CouchDB _replicator document, where it is stored in clear. Anyone with read access to the user's settings or the CouchDB admin data can read the password.
  ```
  settings.setValue( self.moduleName + "/DatabasePassword", self.databasePasswordLineEdit.text )
  ```
  Suggestion: Use https, keep the password out of the replicator document where possible, and document the storage implications. Consider the system keychain or prompting for the password each session.

### D5. Download-and-execute of Python metric scripts from a moving GitHub branch
single; category safety; raised by deepseek; outcome after cross-examination: **not re-checked**
- **deepseek** (major, high confidence, quote verified) [`PythonMetricsCalculator/PythonMetricsCalculator.py:107`](https://github.com/PerkTutor/PerkTutor/blob/b2489393d5454b2ba4e101f2712993887d909931/PythonMetricsCalculator/PythonMetricsCalculator.py#L107): ADDITIONAL_METRICS_URL is 'https://github.com/PerkTutor/PythonMetrics/archive/master.zip' (line 75), i.e. whatever is on the branch at click time, with no checksum or signature. The extracted .py files are loaded as metric scripts and later executed via exec() (line 232), so a compromised or force-pushed upstream branch becomes arbitrary code execution on the user's machine. extractall() also performs no path validation (zip-slip) and writes into the MRML remote cache directory.
  ```
  urlretrieve( PythonMetricsCalculatorLogic.ADDITIONAL_METRICS_URL, metricsFullZipFileName )
  
      # Extract the zip file
      metricsZipFile = zipfile.ZipFile( metricsFullZipFileName )
      metricsZipFile.extractall( metricsDownloadDirectory )
  ```
  Suggestion: Pin the download to a tagged release with a published SHA-256, verify the hash before extraction, extract only expected .py members, and warn the user that downloaded scripts will be executed.

### D6. Shell command injection via FTP helper built from remote database fields
partial; category safety; raised by deepseek, haiku; outcome after cross-examination: **not re-checked**
- **deepseek** (major, high confidence, quote verified) [`PerkTutorCouchDB/PerkTutorCouchDB.py:517`](https://github.com/PerkTutor/PerkTutor/blob/b2489393d5454b2ba4e101f2712993887d909931/PerkTutorCouchDB/PerkTutorCouchDB.py#L517): fileBaseName comes from the CouchDB document (sessionDoc["SessionFileName"], line 508) and localDirectory/serverSessionName/serverFtpClient come from user settings; all are concatenated into a string executed by a shell. A document in the configured (possibly shared/remote) database whose SessionFileName contains shell metacharacters (e.g. `x; rm -rf ~`) is executed on the user's machine when they double-click a search result. The hand-rolled quoting (`\"lcd \"\"` + path + `\"\"\"`) is also broken, so even benign paths with spaces fail.
  ```
  getCommand = serverFtpClient + " " + serverSessionName + " /command " + "\"lcd \"\"" + localDirectory + "\"\"\"" + " \"get \"\"" + fileBaseName + "\"\"\"" + " \"exit\""
      getter = subprocess.Popen( getCommand, shell = True, stderr = subprocess.PIPE )
  ```
  Suggestion: Use subprocess with an argument list and shell=False, or better, use a Python FTP client (ftplib) instead of shelling out to an external FTP client; validate the file name against a strict pattern.
- **haiku** (major, high confidence, quote verified) [`PerkTutorCouchDB/PerkTutorCouchDB.py:517`](https://github.com/PerkTutor/PerkTutor/blob/b2489393d5454b2ba4e101f2712993887d909931/PerkTutorCouchDB/PerkTutorCouchDB.py#L517): getFromFileServer and syncToFileServer concatenate user-entered settings (FTP client path, session name, local directory) and a filename read from the remote CouchDB document into a string run with shell=True. A quote or shell metacharacter in any of these values executes arbitrary commands on the user's machine. The filename in particular comes from the remote database, so a compromised or shared database could inject commands on every client that loads a session.
  ```
  getCommand = serverFtpClient + " " + serverSessionName + " /command " + "\"lcd \"\"" + localDirectory + "\"\"\"" + " \"get \"\"" + fileBaseName + "\"\"\"" + " \"exit\""
        
        getter = subprocess.Popen( getCommand, shell = True, stderr = subprocess.PIPE )
  ```
  Suggestion: Pass an argument list with shell=False. Validate or escape the file name (for example, reject path separators and quotes) and do not rely on the remote document being trusted.

### D7. Submodule fetch is malformed and the installed PythonMetrics files come from that submodule
partial; category packaging; raised by deepseek, haiku; outcome after cross-examination: **not re-checked**
- **deepseek** (major, medium confidence, quote verified) [`PythonMetricsCalculator/CMakeLists.txt:10`](https://github.com/PerkTutor/PerkTutor/blob/b2489393d5454b2ba4e101f2712993887d909931/PythonMetricsCalculator/CMakeLists.txt#L10): WORKING_DIRECTORY is placed inside COMMAND, so it is passed to git as a pathspec instead of being an execute_process keyword; the submodule update therefore fails (and GIT_EXECUTABLE may be unset). The files that CMake installs (PythonMetrics/ElapsedTime.py, PathLength.py, TissueDamage.py, TissuePath.py, TissueTime.py) exist only in the PythonMetrics submodule declared in .gitmodules, which is not present in the repository tree, so a build from a plain clone without submodule support cannot install the metric scripts the module loads at runtime (AddCoreMetricsToScene, line 97).
  ```
  execute_process(
    COMMAND ${GIT_EXECUTABLE} submodule update --init WORKING_DIRECTORY ${CMAKE_CURRENT_SOURCE_DIR}
  )
  ```
  Suggestion: Fix the call to `execute_process(COMMAND ${GIT_EXECUTABLE} submodule update --init WORKING_DIRECTORY ${CMAKE_CURRENT_SOURCE_DIR})` with the keyword outside COMMAND (or vendor the metric scripts into the repository), and confirm the extension build actually initializes submodules.
- **haiku** (minor, medium confidence, quote verified) [`PythonMetricsCalculator/CMakeLists.txt:10`](https://github.com/PerkTutor/PerkTutor/blob/b2489393d5454b2ba4e101f2712993887d909931/PythonMetricsCalculator/CMakeLists.txt#L10): CMake runs 'git submodule update --init' during configuration. The submodule is tracked on branch 'Core', so the content can change between builds and is not pinned to a reviewed commit. Configure also fails silently if git is unavailable. Network access during build is a reproducibility concern.
  ```
  execute_process(
    COMMAND ${GIT_EXECUTABLE} submodule update --init WORKING_DIRECTORY ${CMAKE_CURRENT_SOURCE_DIR}
  )
  ```
  Suggestion: Pin the submodule to a commit, check the result of execute_process, and prefer a declared dependency or a vendored copy of the PythonMetrics scripts.

### D8. exec() of Python source stored in MRML scene nodes
partial; category safety; raised by deepseek, haiku; outcome after cross-examination: **not re-checked**
- **deepseek** (major, medium confidence, quote verified) [`PythonMetricsCalculator/PythonMetricsCalculator.py:229`](https://github.com/PerkTutor/PerkTutor/blob/b2489393d5454b2ba4e101f2712993887d909931/PythonMetricsCalculator/PythonMetricsCalculator.py#L229): Metric scripts are Python source embedded in vtkMRMLMetricScriptNode, which is serialized into .mrml/.mrb scenes. Opening a scene or session file obtained from a colleague, a shared training database, or the FTP server and then computing metrics executes that embedded Python with full Slicer/Python privileges, with no warning. This is a design-level risk for a module whose whole purpose is exchanging session files.
  ```
  for i in range( metricScriptNodes.GetNumberOfItems() ):
        execVars = collections.OrderedDict() # force the defined metric to be the last variable in the dictionary
        currentMetricScriptNode = metricScriptNodes.GetItemAsObject( i )
        exec( currentMetricScriptNode.GetPythonSourceCode(), execVars )
  ```
  Suggestion: Warn the user before executing metric scripts loaded from a scene, and/or restrict metric scripts to a signed/allow-listed set; at minimum document the risk in the module help text.
- **haiku** (major, medium confidence, quote partly verified) [`PythonMetricsCalculator/PythonMetricsCalculator.py:226`](https://github.com/PerkTutor/PerkTutor/blob/b2489393d5454b2ba4e101f2712993887d909931/PythonMetricsCalculator/PythonMetricsCalculator.py#L226): GetFreshMetricModules executes the Python source of every vtkMRMLMetricScriptNode in the current MRML scene with exec(). Those nodes come from scene files (.mrb/.mrml) that a user may open from email or a shared drive. Opening a crafted scene therefore runs arbitrary Python without any prompt. This is a design feature of the metric system, but the user is not warned, and it is the same trust boundary as opening a scene.
  ```
  metricScriptNodes = PythonMetricsCalculatorLogic.GetMRMLScene().GetNodesByClass( "vtkMRMLMetricScriptNode" )
        ...
          exec( currentMetricScriptNode.GetPythonSourceCode(), execVars )
  ```
  Suggestion: Document that metric scripts are executed code and should only come from trusted sources. Consider an explicit user confirmation before executing scripts from newly loaded scenes.

### D9. Rating of safety
rating dispute; category safety; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by majority: concern (2 of 3)**
Ratings: deepseek concern, flash-lite ok, haiku concern

### D10. Rating of environment
rating dispute; category environment; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by the findings: ok (blocking, ok, concern)**
Ratings: deepseek blocking, flash-lite ok, haiku concern

### D11. Rating of packaging
rating dispute; category packaging; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by the findings: ok (concern, ok, minor)**
Ratings: deepseek concern, flash-lite ok, haiku minor

### D12. Rating of license
rating dispute; category license; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by majority: blocking (2 of 3)**
Ratings: deepseek blocking, flash-lite ok, haiku blocking

### D13. Rating of soundness
rating dispute; category soundness; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by the findings: minor (minor, ok, concern)**
Ratings: deepseek minor, flash-lite ok, haiku concern


## Findings from some reviewers

### Committed compiled bytecode and multi-megabyte test data
minor; packaging; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`TissueModelCreator/CMakeLists.txt:5`](https://github.com/PerkTutor/PerkTutor/blob/b2489393d5454b2ba4e101f2712993887d909931/TissueModelCreator/CMakeLists.txt#L5): TissueModelCreator/TissueModelCreator.pyc (16 KB Python 2 bytecode) is committed but never installed by CMake, so it is dead weight that can drift from the source. PythonMetricsCalculator/CMakeLists.txt lines 43 and 47 also commit ~2 MB .mrb bundles (ImageToReference-Sequence.mrb, NeedleToReference-Sequence.mrb) plus a 221 KB transform buffer, which are only installed when BUILD_TESTING is on.
  ```
  set(MODULE_PYTHON_SCRIPTS
    ${MODULE_NAME}.py
    )
  ```
  Suggestion: Remove the .pyc from version control and add a .gitignore; consider hosting the large test bundles outside the repository or generating them at test time.

### Credentials embedded in the URL and written as http:// replicator targets
minor; safety; raised by haiku
- **haiku** (minor, medium confidence, quote verified) [`PerkTutorCouchDB/PerkTutorCouchDB.py:403`](https://github.com/PerkTutor/PerkTutor/blob/b2489393d5454b2ba4e101f2712993887d909931/PerkTutorCouchDB/PerkTutorCouchDB.py#L403): updateReplicatorDocs builds 'http://' + remoteAddress where remoteAddress includes username:password@. The user sees no warning that the password is transmitted unencrypted. This is the same data path as the QSettings issue above.
  ```
  pushDoc[ "target" ] = "http://" + remoteAddress + "/" + self.database.name
  ```
  Suggestion: Default to https, or warn the user when the scheme is http.

### No documentation, tutorial, or working tests
minor; utility; raised by deepseek, haiku
- **deepseek** (minor, high confidence, quote verified) [`TissueModelCreator/TissueModelCreator.py:596`](https://github.com/PerkTutor/PerkTutor/blob/b2489393d5454b2ba4e101f2712993887d909931/TissueModelCreator/TissueModelCreator.py#L596): README.md is 19 bytes and SkillAssessment/README.md is 17 bytes; the C++ test drivers have their test sources commented out and the Python tests are stubs, so nothing verifies the metric or skill-assessment math. Users must rely on the external perktutor.org site, and there is no statement that skill scores are for training/research and not for credentialing or clinical decisions.
  ```
  self.delayDisplay('Tests are not implemented for TissueModelCreator')
  ```
  Suggestion: Add a README with install/usage steps and a sample-data walkthrough, implement at least the PythonMetricsCalculator tests that the bundled Data/ scenes were clearly built for, and add a research-use disclaimer.
- **haiku** (info, high confidence, quote verified, other lines) [`TissueModelCreator/TissueModelCreator.py:596`](https://github.com/PerkTutor/PerkTutor/blob/b2489393d5454b2ba4e101f2712993887d909931/TissueModelCreator/TissueModelCreator.py#L596): PerkTutorCouchDB/Testing/Python/CMakeLists.txt and SkillAssessment/Testing/Python/CMakeLists.txt have their test registration commented out. TissueModelCreator's test only calls delayDisplay with 'Tests are not implemented'. This limits confidence in the metric and skill-assessment code.
  ```
  self.delayDisplay('Tests are not implemented for TissueModelCreator')
  ```
  Suggestion: Add meaningful tests or document the validation that exists. Enable the disabled test registrations where they work.

### Retry loops leave result variables undefined and errors are only logged
minor; soundness; raised by deepseek, haiku
- **deepseek** (minor, high confidence, quote verified, other lines) [`PerkTutorCouchDB/PerkTutorCouchDB.py:442`](https://github.com/PerkTutor/PerkTutor/blob/b2489393d5454b2ba4e101f2712993887d909931/PerkTutorCouchDB/PerkTutorCouchDB.py#L442): If every attempt raises, allSessions (line 474) and queryResults (line 504) are never assigned, so the user gets a NameError traceback instead of a message. All failures are reported with logging.warning/logging.error rather than a dialog, so a user whose CouchDB or FTP client is misconfigured sees nothing in the GUI. uploadSession also calls os.makedirs(localDirectory) with whatever string is in settings, which raises if the setting is empty.
  ```
  connectAttempts = MAX_CONNECT_ATTEMPTS
      while ( connectAttempts > 0 ):
        try:
          allSessions = self.database.view( DESIGN_DOC_VIEW_PATH + "trial", include_docs = True )
          break
  ```
  Suggestion: Initialise the result variables to empty values, surface failures with slicer.util.errorDisplay/warningDisplay, and validate the local directory setting before use.
- **haiku** (minor, medium confidence, quote verified) [`PerkTutorCouchDB/PerkTutorCouchDB.py:464`](https://github.com/PerkTutor/PerkTutor/blob/b2489393d5454b2ba4e101f2712993887d909931/PerkTutorCouchDB/PerkTutorCouchDB.py#L464): In searchForSession and loadSession, the retry loop only assigns allSessions/queryResults on success. If all attempts fail, the code reaches the later use with an undefined name (NameError), and in loadSession the failure is hidden by a bare except. The error is never reported to the user.
  ```
  allSessions = self.database.view( DESIGN_DOC_VIEW_PATH + "trial", include_docs = True )
            break
          except:
  ```
  Suggestion: Check the retry result explicitly and show a Slicer error message. Catch specific exceptions instead of bare except.

### loadSession indexes rows[0] without checking for an empty result
minor; soundness; raised by haiku
- **haiku** (minor, medium confidence, quote verified) [`PerkTutorCouchDB/PerkTutorCouchDB.py:504`](https://github.com/PerkTutor/PerkTutor/blob/b2489393d5454b2ba4e101f2712993887d909931/PerkTutorCouchDB/PerkTutorCouchDB.py#L504): If a search result has no matching document (for example, the session was deleted), queryResults.rows[0] raises IndexError inside a Qt slot. The user gets no feedback.
  ```
  sessionDoc = queryResults.rows[ 0 ].doc
  ```
  Suggestion: Check len(queryResults.rows) before indexing and report the failure to the user.


## Reviewer summaries

### DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`): needs fixes
Substantial, research-grade training extension, but not ready as-is. Blocking: PerkTutorCouchDB.py installs the `couchdb` PyPI package at module import (i.e. at Slicer startup for every user), and the repository has no license file at all, so distribution permission is unverified. Major: shell=True FTP commands built from remote database content (command injection), download-and-exec of a moving `master.zip` of Python metric scripts, `exec()` of Python source stored in MRML scene nodes, and DB credentials stored in plain text and sent over plain HTTP. Packaging risk: the PythonMetrics submodule is fetched by a malformed `execute_process`, yet its .py files are what CMake installs. Soundness/utility issues are minor (stub tests, 19-byte README).
Not checked: Contents and license of the PythonMetrics submodule (https://github.com/PerkTutor/PythonMetrics.git, branch Core) — not present in the repository tree and no network access; Whether Slicer's extension build system initializes git submodules, which determines if the malformed execute_process actually breaks the build; CI/build results for this revision; the catalog entry pins scm_revision 'master', so the exact reviewed commit b2489393d5454b2ba4e101f2712993887d909931 could not be resolved; Binary contents of the committed .mrb/.stl/.h5 test data and the .pyc file; Most C++ module sources (TransformRecorder, WorkflowSegmentation, PerkEvaluator logic/widgets) were only skimmed via search, not read line by line; The CouchDB server side (design documents, replication security) and the external FTP client invoked by the module
Questions for the author: Why is `slicer.util.pip_install('couchdb')` executed at module import rather than on explicit user action?; Which license applies to PerkTutor and to the PythonMetrics submodule? Can a LICENSE file be added at the repository root?; Does the extension build reliably from a fresh clone, given that PythonMetrics/*.py are installed from a submodule and the `execute_process` call passes WORKING_DIRECTORY as a git argument?; Is there a reason the FTP transfer uses `subprocess.Popen(..., shell=True)` with database-supplied file names instead of ftplib?; Should users be warned that opening a scene containing metric scripts executes embedded Python, and that 'Download Additional Metrics' executes code from the current master branch?

### Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`): no concerns
PerkTutor is a mature and well-structured 3D Slicer extension for needle intervention training and operator performance analysis. Code review of CMake files, Python modules, and C++ source code reveals no safety, packaging, environment, or soundness concerns. All admission requirements are fully met.
Not checked: All third-party dataset models and complete source code of optional experimental modules

### Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`): needs fixes
I reviewed the root CMake/.gitmodules, the PerkTutorCouchDB and PythonMetricsCalculator Python modules, and the C++ module headers/CMake from the file listing. I found no obfuscated or malicious code and no telemetry. The main concerns are: no LICENSE file in the repository root, which blocks distribution permission; shell=True command construction from settings and remote database content; a database password stored in plaintext QSettings and embedded in an http:// URL; runtime exec() of scene-supplied metric scripts; a build-time git submodule fetch from a branch; and an import-time pip install of couchdb. Coverage was partial: most C++ sources and the SkillAssessment logic were not read.
Not checked: Most C++ sources in PerkEvaluator, TransformRecorder, WorkflowSegmentation, and TargetFiducials were not read. Only headers and CMake were inspected for some modules, so memory safety and file I/O there are unverified.; The SkillAssessment Python logic (SkillAssessment.py and the AssessmentMethods files) was not read beyond headers and the Fuzzy.py excerpt.; PythonMetricsCalculator.py was read only partially (lines 1-60 and 215-250), and the rest of the file was not inspected.; The PythonMetrics submodule contents at https://github.com/PerkTutor/PythonMetrics.git (branch Core) were not accessible and were not reviewed.; The scm_revision 'master' was not resolved to a commit, and no CI build or load results were available.; The binary .mrb test data and the .pyc file were not inspected.; The catalog's build_dependencies are empty, but Sequences and TransformRecorder are referenced. Their availability in Slicer core was not verified against the target Slicer version.
Questions for the author: Which license governs the code and the bundled Data/ test files? Please add a LICENSE file to the repository root.; Why is shell=True used for the FTP client, and can the remote SessionFileName be validated before it is passed to the shell?; Should the remote database be reached over https, and should the password be stored outside plaintext QSettings?; Can the couchdb package installation be moved behind a user prompt or into the module setup?; Can the PythonMetrics submodule be pinned to a commit, and can the tip of the Core branch be reviewed before each release?

