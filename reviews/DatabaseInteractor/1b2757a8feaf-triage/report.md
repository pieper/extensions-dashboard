# AI review: DatabaseInteractor

> **AI-generated review, not yet checked by a maintainer.** Several AI models (listed below) read this extension's source as text; nothing was run. Findings can be wrong. Quotes were checked automatically against the source; anything marked *unverified* may be invented. A Slicer maintainer's verdict, when there is one, is shown on the dashboard.

- Source: https://github.com/DCBIA-OrthoLab/DatabaseInteractorExtension.git at commit `1b2757a8feaf5c7aff3534acdf9910ecc46874fc`
- Context: Extensions Index catalog entry
- Panel: triage (Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`), Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`), DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`))
- Reviewed 2026-12-14T09:51:17Z; cost $0.03

## Overall

| Criterion | deepseek | flash-lite | haiku |
|---|---|---|---|
| safety | concern | ok | concern |
| environment | minor | ok | minor |
| packaging | ok | ok | ok |
| license | ok | ok | ok |
| soundness | concern | ok | concern |
| utility | minor | ok | minor |
| **overall** | needs fixes | no concerns | needs fixes |

## What each reviewer says the extension does

- **deepseek**: DatabaseInteractor lets a user log in to a CouchDB/Clusterpost server (the DCBIA-OrthoLab "shiny-tooth" website) from Slicer to browse, download and upload patient collections and attachments, and optionally to run Slicer CLI modules as remote jobs or to serve the local Slicer instance as a compute node. It targets research users of that specific database.
- **flash-lite**: DatabaseInteractor is a 3D Slicer scripted module that interacts with online databases and local folders to download, upload, manage, and compute clinical and morphological patient data and jobs via a clusterpost server.
- **haiku**: DatabaseInteractor is a Slicer module that lets users log in to a CouchDB-backed web server (the DCBIA/NIRAL 'shiny-tooth' service) to download and upload morphological data organised by collection and patient, and to submit Slicer CLI jobs to the server. It can also poll the server for queued jobs and run them on the user's own Slicer instance. It is intended for research groups with server accounts.

## Automatic checks (no AI; no vote removes these)

- **check**: Runs code built at run time (exec/eval), [`DatabaseInteractor/DatabaseInteractor.py:58`](https://github.com/DCBIA-OrthoLab/DatabaseInteractorExtension/blob/1b2757a8feaf5c7aff3534acdf9910ecc46874fc/DatabaseInteractor/DatabaseInteractor.py#L58): `scriptedModulesPath = eval('slicer.modules.%s.path' % self.moduleName.lower())`
- **check**: Downloads over plain HTTP (slicer.kitware.com), [`DatabaseInteractor/DatabaseInteractor.py:1521`](https://github.com/DCBIA-OrthoLab/DatabaseInteractorExtension/blob/1b2757a8feaf5c7aff3534acdf9910ecc46874fc/DatabaseInteractor/DatabaseInteractor.py#L1521): `('http://slicer.kitware.com/midas3/download?items=5767', 'FA.nrrd'),`

## Disagreements (start here)

### D1. Auto-compute runs server-supplied jobs with server-controlled arguments and paths
single; category safety; raised by haiku; outcome after cross-examination: **not re-checked**
- **haiku** (major, medium confidence, quote partly verified) [`DatabaseInteractor/DatabaseInteractor.py:1184`](https://github.com/DCBIA-OrthoLab/DatabaseInteractorExtension/blob/1b2757a8feaf5c7aff3534acdf9910ecc46874fc/DatabaseInteractor/DatabaseInteractor.py#L1184): Once the user enables auto-compute, a timer polls the server for QUEUE jobs (lines 1160-1162) and runs any installed Slicer CLI module named by job['executable'] with arguments taken from the server response. There is no per-job confirmation, and a positional argument is appended verbatim. A compromised server or a malicious job can therefore pass arbitrary paths to a CLI that writes files, and attachment names are joined into local paths without sanitisation, for example at line 1196 os.path.join(jobpath, attachment) with the server's attachment name and line 1162 job['_id'] at line 1170. Shell injection is not possible because subprocess is called without shell=True.
  ```
  for parameter in job["parameters"]:
                  if not parameter["name"] == "" and not parameter["flag"] == "":
                      ...
                  elif parameter["flag"] == "":
                      command.append(parameter["name"])
  ```
  Suggestion: Require explicit per-job user approval, or at least a visible confirmation of the executable and arguments. Restrict the executable to an allowlist. Sanitise attachment and output names with os.path.basename and reject anything that resolves outside jobpath. Validate job['_id'].

### D2. Collection download writes str chunks into a binary file
single; category soundness; raised by deepseek; outcome after cross-examination: **not re-checked**
- **deepseek** (major, high confidence, quote verified) [`DatabaseInteractor/DatabaseInteractor.py:624`](https://github.com/DCBIA-OrthoLab/DatabaseInteractorExtension/blob/1b2757a8feaf5c7aff3534acdf9910ecc46874fc/DatabaseInteractor/DatabaseInteractor.py#L624): onDownloadCollectionButton takes the response .text (a str) and then writes it chunk-by-chunk into a file opened 'wb+' (lines 631-634), which raises TypeError in Python 3. The 'Download entire collection' button therefore fails partway through, leaving a partially populated folder and a .DBIDescriptor that later upload logic depends on.
  ```
                      data = self.DatabaseInteractorLib.getAttachment(documentId, attachments, None).text
                      # Save the document
                      file = open(os.path.join(collectionPath, patientId, date[:10], '.DBIDescriptor'), 'w+')
  ```
  Suggestion: Stream the response with iter_content into a binary file, as onDownloadButton does, and report failures to the user.

### D3. Python 2 xrange makes 'Create a task' fail with NameError
partial; category soundness; raised by deepseek, haiku; outcome after cross-examination: **not re-checked**
- **deepseek** (major, high confidence, quote verified) [`DatabaseInteractor/DatabaseInteractor.py:957`](https://github.com/DCBIA-OrthoLab/DatabaseInteractorExtension/blob/1b2757a8feaf5c7aff3534acdf9910ecc46874fc/DatabaseInteractor/DatabaseInteractor.py#L957): Slicer's Python is Python 3, where xrange does not exist, so createJobFromModule raises NameError as soon as the user presses Apply on a CLI widget in the task creator. The advertised 'create a job based on a Slicer CLI' feature therefore does not work at all.
  ```
              for groupIndex in xrange(0, node.GetNumberOfParameterGroups()):
                  for parameterIndex in xrange(0, node.GetNumberOfParametersInGroup(groupIndex)):
  ```
  Suggestion: Use range().
- **haiku** (minor, high confidence, quote verified) [`DatabaseInteractor/DatabaseInteractor.py:957`](https://github.com/DCBIA-OrthoLab/DatabaseInteractorExtension/blob/1b2757a8feaf5c7aff3534acdf9910ecc46874fc/DatabaseInteractor/DatabaseInteractor.py#L957): xrange does not exist in Slicer's Python 3, so the 'Create a task' apply path raises NameError. Also, displayConsole.append(out) at line 1230 receives bytes from subprocess.PIPE, which raises TypeError in Python 3. That error is caught by the broad except, so the job is marked FAIL without the cause being reported.
  ```
  for groupIndex in xrange(0, node.GetNumberOfParameterGroups()):
                    for parameterIndex in xrange(0, node.GetNumberOfParametersInGroup(groupIndex)):
  ```
  Suggestion: Use range, decode subprocess output with text=True or .decode(), and report exceptions to the user.

### D4. Remote job listener executes CLI commands built from server data
partial; category safety; raised by deepseek, haiku; outcome after cross-examination: **not re-checked**
- **deepseek** (major, high confidence, quote verified) [`DatabaseInteractor/DatabaseInteractor.py:1175`](https://github.com/DCBIA-OrthoLab/DatabaseInteractorExtension/blob/1b2757a8feaf5c7aff3534acdf9910ecc46874fc/DatabaseInteractor/DatabaseInteractor.py#L1175): When the user presses Connect in the 'Auto compute tasks' panel, a timer polls the server for QUEUE jobs and runJob builds an argv list from the job's parameters and runs it with subprocess.Popen (line 1228), then uploads stdout/stderr and every new file in the job folder back to the server. The executable is restricted to installed Slicer CLI modules, but the parameters are entirely server-controlled, so a compromised or impersonated server can make the user's Slicer run any installed CLI module with arbitrary input/output paths and receive the results. This is the advertised feature, but it is a powerful remote-execution channel that is enabled with a single click and no warning about what the server will be allowed to do.
  ```
          if hasattr(slicer.modules, job["executable"].lower()):
              executableNode = getattr(slicer.modules, job["executable"].lower())
  ```
  Suggestion: Show an explicit confirmation/warning before enabling the listener, restrict parameters to the CLI module's declared parameter names, and refuse absolute paths or paths outside the job folder.
- **haiku** (minor, medium confidence, quote verified) [`DatabaseInteractor/DatabaseInteractor.py:1170`](https://github.com/DCBIA-OrthoLab/DatabaseInteractorExtension/blob/1b2757a8feaf5c7aff3534acdf9910ecc46874fc/DatabaseInteractor/DatabaseInteractor.py#L1170): The folder is inside Slicer's temporary path, so it is module-owned, but job['_id'] comes from the server and is not validated. An ID containing path separators could point the rmtree outside the temporary folder. This is a concrete path-traversal risk given that the server is the input.
  ```
  jobpath = os.path.join(slicer.app.temporaryPath, job["_id"])
          if os.path.exists(jobpath):
              shutil.rmtree(jobpath)
  ```
  Suggestion: Validate job['_id'] against a safe pattern before using it in a path.

### D5. Server-supplied attachment/output names are joined into paths without sanitisation (path traversal)
single; category safety; raised by deepseek; outcome after cross-examination: **not re-checked**
- **deepseek** (major, high confidence, quote verified) [`DatabaseInteractor/DatabaseInteractor.py:1195`](https://github.com/DCBIA-OrthoLab/DatabaseInteractorExtension/blob/1b2757a8feaf5c7aff3534acdf9910ecc46874fc/DatabaseInteractor/DatabaseInteractor.py#L1195): In runJob the attachment names and output names come from the job document returned by the server and are used directly in os.path.join(jobpath, ...) for writing (line 1196) and for creating files (line 1217 `file = open(os.path.join(jobpath, output["name"]), 'w+')`). A name such as '../../../../home/user/.bashrc' escapes the temporary job folder and overwrites arbitrary files the user can write. The same pattern exists in onDownloadCollectionButton (lines 618-635) where patientId, date and attachment names from the server JSON are joined under the user-chosen destination folder.
  ```
              for attachment in job["_attachments"]:
                  self.ClusterpostLib.getAttachment(job["_id"], attachment, os.path.join(jobpath, attachment))
  ```
  Suggestion: Sanitise every server-supplied name with os.path.basename and verify the resolved path stays inside the intended folder (os.path.realpath + commonpath check) before opening it.

### D6. TLS certificate verification disabled on every request, including login
partial; category safety; raised by deepseek, haiku; outcome after cross-examination: **not re-checked**
- **deepseek** (major, high confidence, quote verified) [`DatabaseInteractor/DatabaseInteractorLib.py:278`](https://github.com/DCBIA-OrthoLab/DatabaseInteractorExtension/blob/1b2757a8feaf5c7aff3534acdf9910ecc46874fc/DatabaseInteractor/DatabaseInteractorLib.py#L278): Every call in DatabaseInteractorLib.py (lines 19-299) and ClusterpostLib.py (lines 28-172) passes verify=False, so the user's email/password, the JWT bearer token and all patient attachments travel over an unauthenticated TLS channel. Anyone able to intercept the connection (hostile Wi-Fi, ARP/DNS spoofing, a proxy) can capture the credentials and the token and then read or modify the patient data on the server. The module's own help text points users at an https:// server, so users will reasonably believe the connection is protected.
  ```
              response = requests.post(url=self.server + 'auth/login', data=json.dumps(payload),
                                       headers={'alg': 'HS256', 'typ': 'JWT'}, verify=False)
              self.token = response.json()['token']
  ```
  Suggestion: Remove verify=False (use the default CA bundle) or, if the pilot server uses a self-signed certificate, ship that CA certificate and pass verify=<path>; at minimum warn the user explicitly before connecting without verification.
- **haiku** (major, high confidence, quote verified) [`DatabaseInteractor/DatabaseInteractorLib.py:278`](https://github.com/DCBIA-OrthoLab/DatabaseInteractorExtension/blob/1b2757a8feaf5c7aff3534acdf9910ecc46874fc/DatabaseInteractor/DatabaseInteractorLib.py#L278): Login sends the email and password, and every later call sends 'Authorization: Bearer <token>', with verify=False (almost every method in this file does this). A network attacker on the path, or a spoofed server, can capture credentials and tokens and read or modify the research data. The ClusterpostLib.getUser call at line 28-30 also uses verify=False even though self.verify exists. The server URL is user-supplied, so this is not limited to a known host.
  ```
  response = requests.post(url=self.server + 'auth/login', data=json.dumps(payload),
                                         headers={'alg': 'HS256', 'typ': 'JWT'}, verify=False)
  ```
  Suggestion: Use verify=True by default, and expose a setting only for a deliberate, documented self-signed-certificate case. Pass self.verify consistently in ClusterpostLib and DatabaseInteractorLib.

### D7. exit() is never called by Slicer, so CLI Apply buttons stay rewired to remote job submission
single; category soundness; raised by deepseek; outcome after cross-examination: **not re-checked**
- **deepseek** (major, high confidence, quote verified) [`DatabaseInteractor/DatabaseInteractor.py:485`](https://github.com/DCBIA-OrthoLab/DatabaseInteractorExtension/blob/1b2757a8feaf5c7aff3534acdf9910ecc46874fc/DatabaseInteractor/DatabaseInteractor.py#L485): ScriptedLoadableModuleWidget calls cleanup(), not exit(), so the restore loop in exit() never runs. executableSelected (lines 930-933) disconnects the CLI module's ApplyPushButton and reconnects it to createJobFromModule; after the user leaves DatabaseInteractor, pressing Apply in that CLI module (e.g. from its own module panel) silently submits a remote job instead of running locally. The disconnect also uses 'clicked()' while the reconnect uses 'clicked(bool)', so the restore would not be reliable even if it ran.
  ```
      def exit(self):
          """ 
              Function used to reset the CLI widget when exiting the module 
          """
  ```
  Suggestion: Rename to cleanup(), call super().cleanup(), and store/restore the original connection with matching signatures.

### D8. Rating of safety
rating dispute; category safety; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by majority: concern (2 of 3)**
Ratings: deepseek concern, flash-lite ok, haiku concern

### D9. Rating of soundness
rating dispute; category soundness; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by majority: concern (2 of 3)**
Ratings: deepseek concern, flash-lite ok, haiku concern


## Findings from some reviewers

### Catalog points to the moving branch 'master' rather than a fixed revision
minor; packaging; raised by haiku; **quote not found in source**
- **haiku** (minor, medium confidence, quote file not found) [`DatabaseInteractor.json:1`](https://github.com/DCBIA-OrthoLab/DatabaseInteractorExtension/blob/1b2757a8feaf5c7aff3534acdf9910ecc46874fc/DatabaseInteractor.json#L1): The index builds whatever master contains at build time, so the code users receive may change without catalog review. This is allowed by policy but reduces traceability to a reviewed commit. I did not resolve it to a commit SHA.
  ```
  "scm_revision": "master",
  ```
  Suggestion: Pin scm_revision to a reviewed commit SHA in future updates.

### Documentation depends on one specific server; no clinical-use disclaimer
minor; utility; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`README.md:6`](https://github.com/DCBIA-OrthoLab/DatabaseInteractorExtension/blob/1b2757a8feaf5c7aff3534acdf9910ecc46874fc/README.md#L6): The module only works against the project's own AWS/Clusterpost instance and requires an account obtained by emailing the authors; there is no tutorial, sample data or API description, and no statement that the tool is for research use only. Users handling patient data have no guidance on what is uploaded or where.
  ```
  This extension contains multiple panels that allow the user to manage data from a CouchDB database stored on a server. It has been developed to work with this [website](https://ec2-52-42-49-63.us-west-2.compute.amazonaws.com:8180/DCBIA-OrthoLab/public/), so the user will need to have an account on the website.
  ```
  Suggestion: Document the server API and the data flow (what is uploaded, to which host), add a research-use disclaimer, and provide a way to point at a test server.

### Hardcoded account credentials committed in the test class
minor; safety; raised by deepseek, haiku
- **deepseek** (minor, medium confidence, quote verified) [`DatabaseInteractor/DatabaseInteractor.py:1402`](https://github.com/DCBIA-OrthoLab/DatabaseInteractorExtension/blob/1b2757a8feaf5c7aff3534acdf9910ecc46874fc/DatabaseInteractor/DatabaseInteractor.py#L1402): Two sets of plaintext credentials are committed (lines 1403-1404 and 1567-1568 'algiedi85@​gmail.com' / '123Algiedi!'). They target localhost, but if these are real accounts on the project server they are now public and should be considered compromised; they also make the shipped test unusable for anyone else.
  ```
          server = 'http://localhost:8180/'
          user = 'clement.mirabel@gmail.com'
          password = 'Password1234'
  ```
  Suggestion: Remove the credentials from the source, read them from environment variables or a local untracked config, and rotate the accounts if they are real.
- **haiku** (minor, high confidence, quote verified) [`DatabaseInteractor/DatabaseInteractor.py:1566`](https://github.com/DCBIA-OrthoLab/DatabaseInteractorExtension/blob/1b2757a8feaf5c7aff3534acdf9910ecc46874fc/DatabaseInteractor/DatabaseInteractor.py#L1566): A real-looking email and password are committed in the module source and shipped to every user. Test_Login (lines 1402-1404) also embeds a password. This exposes a credential to anyone who reads the code, and the account may still be valid on the production server.
  ```
  self.clusterpost.userLogin({
              "email": "algiedi85@gmail.com",
              "password": "123Algiedi!"
  ```
  Suggestion: Remove the credentials, read them from environment variables for tests, and rotate any password that has been published.

### JWT token persisted in plaintext and silently reused at module open
minor; safety; raised by deepseek, haiku
- **deepseek** (minor, high confidence, quote verified) [`DatabaseInteractor/DatabaseInteractor.py:55`](https://github.com/DCBIA-OrthoLab/DatabaseInteractorExtension/blob/1b2757a8feaf5c7aff3534acdf9910ecc46874fc/DatabaseInteractor/DatabaseInteractor.py#L55): The bearer token is written unencrypted to Slicer's temporary directory (line 510-512) and read back at setup (lines 457-465), where the module immediately reconnects and queries the server without asking the user. Any other local process or user with access to the temp directory can read the token and act as the user against the database; the token also survives until the temp folder is cleaned.
  ```
          self.tokenFilePath = os.path.join(slicer.app.temporaryPath, 'user.slicer_token')
          self.serverFilePath = os.path.join(slicer.app.temporaryPath, 'user.slicer_server')
  ```
  Suggestion: Store the token with restrictive permissions (or in Slicer's settings with a clear opt-in 'remember me' checkbox) and require an explicit action before reconnecting.
- **haiku** (minor, high confidence, quote verified) [`DatabaseInteractor/DatabaseInteractor.py:57`](https://github.com/DCBIA-OrthoLab/DatabaseInteractorExtension/blob/1b2757a8feaf5c7aff3534acdf9910ecc46874fc/DatabaseInteractor/DatabaseInteractor.py#L57): The eval input is a hardcoded constant, so there is no injection path. It is a poor idiom that should be replaced by getattr(slicer.modules, ...). Judged a harmless mistake, not deliberate.
  ```
  self.moduleName = 'DatabaseInteractor'
          scriptedModulesPath = eval('slicer.modules.%s.path' % self.moduleName.lower())
  ```
  Suggestion: Replace with getattr(getattr(slicer.modules, self.moduleName.lower()), 'path').

### Job execution blocks the GUI thread and swallows errors
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`DatabaseInteractor/DatabaseInteractor.py:1160`](https://github.com/DCBIA-OrthoLab/DatabaseInteractorExtension/blob/1b2757a8feaf5c7aff3534acdf9910ecc46874fc/DatabaseInteractor/DatabaseInteractor.py#L1160): overflow() is a QTimer slot on the main thread and calls runJob, which downloads attachments, runs a CLI to completion (p.communicate()) and uploads results. Slicer freezes for the whole job, and any exception is only written to stderr.err and uploaded, never shown to the user. The timer is also restarted inside the slot, so a slow job delays the next poll.
  ```
          jobs = self.ClusterpostLib.getJobs(jobstatus='QUEUE')
          if jobs:
              self.runJob(jobs[0])
  ```
  Suggestion: Run the job in a slicer.util.thread or a worker QThread with progress reporting, and surface failures in the UI.

### Registered unittest cannot pass: needs a live server and references a non-existent widget attribute
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`DatabaseInteractor/DatabaseInteractor.py:1358`](https://github.com/DCBIA-OrthoLab/DatabaseInteractorExtension/blob/1b2757a8feaf5c7aff3534acdf9910ecc46874fc/DatabaseInteractor/DatabaseInteractor.py#L1358): DatabaseInteractor/CMakeLists.txt registers this class as a ctest (slicer_add_python_unittest), but setUp reads slicer.modules.DatabaseInteractorWidget, which is not how Slicer exposes module widgets, and the tests require a Clusterpost server on http://localhost:8180 with the hardcoded accounts. The test therefore fails for every user and in CI, giving no regression coverage.
  ```
          self.widget = slicer.modules.DatabaseInteractorWidget
          self.DatabaseInteractorLib = self.widget.DatabaseInteractorLib
  ```
  Suggestion: Make the tests self-contained (mock the HTTP layer) or skip them when no server is configured, and fix the widget lookup.

### Removed/typo'd Slicer API calls in fileLoader
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`DatabaseInteractor/DatabaseInteractor.py:1302`](https://github.com/DCBIA-OrthoLab/DatabaseInteractorExtension/blob/1b2757a8feaf5c7aff3534acdf9910ecc46874fc/DatabaseInteractor/DatabaseInteractor.py#L1302): slicer.util.loadFiducialList no longer exists in current Slicer and line 1307 calls slicer.util.loadTrandform (typo), so loading a transform attachment raises AttributeError and fiducial loading fails. Downloaded transforms cannot be loaded.
  ```
              if not slicer.util.loadFiducialList(filepath):
                  if not slicer.util.loadAnnotationFiducial(filepath):
                      slicer.util.loadNodeFromFile(filepath)
  ```
  Suggestion: Use slicer.util.loadTransform and slicer.util.loadMarkupsFiducialList, and wrap loading in try/except with a user-visible error.

### Sample data downloaded over plain HTTP without integrity check
minor; safety; raised by deepseek, haiku
- **deepseek** (minor, high confidence, quote verified) [`DatabaseInteractor/DatabaseInteractor.py:1520`](https://github.com/DCBIA-OrthoLab/DatabaseInteractorExtension/blob/1b2757a8feaf5c7aff3534acdf9910ecc46874fc/DatabaseInteractor/DatabaseInteractor.py#L1520): test_importData fetches a sample volume over unencrypted HTTP and writes it to the temporary path with no checksum, so a network attacker could substitute arbitrary content that is then loaded into Slicer by test_getAttachment. This is test-only code (not run at startup), which limits the impact, but the download should still be HTTPS and verified.
  ```
          downloads = (
              ('http://slicer.kitware.com/midas3/download?items=5767', 'FA.nrrd'),
          )
  ```
  Suggestion: Use https:// and verify a known SHA256 of FA.nrrd before use.
- **haiku** (minor, high confidence, quote verified) [`DatabaseInteractor/DatabaseInteractor.py:1520`](https://github.com/DCBIA-OrthoLab/DatabaseInteractorExtension/blob/1b2757a8feaf5c7aff3534acdf9910ecc46874fc/DatabaseInteractor/DatabaseInteractor.py#L1520): The file is fetched over HTTP with no integrity check, but only inside the test case, not at normal module use. The risk is limited to test runs. Judged a harmless mistake; this should use HTTPS and ideally a checksum.
  ```
  downloads = (
              ('http://slicer.kitware.com/midas3/download?items=5767', 'FA.nrrd'),
          )
  ```
  Suggestion: Use https:// and verify a checksum, or fetch via SampleData.

### Session token and server address stored in plain text in the temporary folder
minor; safety; raised by haiku
- **haiku** (minor, medium confidence, quote verified) [`DatabaseInteractor/DatabaseInteractor.py:510`](https://github.com/DCBIA-OrthoLab/DatabaseInteractorExtension/blob/1b2757a8feaf5c7aff3534acdf9910ecc46874fc/DatabaseInteractor/DatabaseInteractor.py#L510): The bearer token is written as plain text to user.slicer_token in Slicer's temporary folder, where other local users or processes may read it. The token is reused on the next launch (lines 457-466). On disconnect the file is emptied (lines 555-556) but the token is not invalidated on the server.
  ```
  file = open(self.tokenFilePath, 'w+')
                    file.write(token)
  ```
  Suggestion: Store the token with a restrictive file mode or in the OS keyring, and invalidate it server-side on disconnect.

### onDownloadButton can reference an unbound documentId and closes the file twice
minor; soundness; raised by deepseek, haiku
- **deepseek** (minor, high confidence, quote verified) [`DatabaseInteractor/DatabaseInteractor.py:562`](https://github.com/DCBIA-OrthoLab/DatabaseInteractorExtension/blob/1b2757a8feaf5c7aff3534acdf9910ecc46874fc/DatabaseInteractor/DatabaseInteractor.py#L562): documentId is only assigned when a matching attachment is found, so a stale selection raises UnboundLocalError; and if getAttachment returns -1 the file is never opened, so the unconditional file.close() at line 574 raises NameError. Errors are not shown to the user.
  ```
          for items in self.morphologicalData:
              if "_attachments" in items:
                  for attachments in items["_attachments"].keys():
                      if attachments == self.downloadAttachmentSelector.currentText:
                          documentId = items["_id"]
  ```
  Suggestion: Initialise documentId = None, check it before use, and report failures via slicer.util.errorDisplay.
- **haiku** (minor, high confidence, quote verified) [`DatabaseInteractor/DatabaseInteractor.py:570`](https://github.com/DCBIA-OrthoLab/DatabaseInteractorExtension/blob/1b2757a8feaf5c7aff3534acdf9910ecc46874fc/DatabaseInteractor/DatabaseInteractor.py#L570): If getAttachment returns -1, file is never bound and file.close() raises NameError or closes a stale handle. The file is also loaded afterwards even when the download failed, and an error is not shown to the user.
  ```
  if data != -1:
              with open(filePath, 'wb+') as file:
                  for chunk in data.iter_content(2048):
                      file.write(chunk)
          file.close()
  ```
  Suggestion: Remove the stray file.close(), return early on failure, and show an error message.

### sys.path modified with a generic 'requests' directory at import
minor; environment; raised by deepseek, haiku
- **deepseek** (minor, high confidence, quote verified) [`DatabaseInteractor/DatabaseInteractorLib.py:1`](https://github.com/DCBIA-OrthoLab/DatabaseInteractorExtension/blob/1b2757a8feaf5c7aff3534acdf9910ecc46874fc/DatabaseInteractor/DatabaseInteractorLib.py#L1): Importing DatabaseInteractorLib appends a directory named 'requests' to sys.path for the whole Slicer process. The directory does not exist in the repository, so today it is a no-op, but if such a folder were ever added it would shadow Slicer's bundled requests for every other module. No packages are installed and no other global state is touched.
  ```
  import os,sys
  sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)),'requests/'))
  import requests
  ```
  Suggestion: Delete the sys.path line and rely on Slicer's bundled requests.
- **haiku** (info, high confidence, quote verified) [`DatabaseInteractor/DatabaseInteractorLib.py:2`](https://github.com/DCBIA-OrthoLab/DatabaseInteractorExtension/blob/1b2757a8feaf5c7aff3534acdf9910ecc46874fc/DatabaseInteractor/DatabaseInteractorLib.py#L2): The module appends a path to sys.path that does not exist in the repository, so it has no effect. It is a leftover that could shadow packages if such a folder is added later. Judged a harmless mistake.
  ```
  sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)),'requests/'))
  ```
  Suggestion: Remove the line and rely on Slicer's bundled requests.

### eval() on a hardcoded module name is unnecessary but not injectable
info; safety; raised by deepseek
- **deepseek** (info, high confidence, quote verified) [`DatabaseInteractor/DatabaseInteractor.py:57`](https://github.com/DCBIA-OrthoLab/DatabaseInteractorExtension/blob/1b2757a8feaf5c7aff3534acdf9910ecc46874fc/DatabaseInteractor/DatabaseInteractor.py#L57): The flagged eval only interpolates the constant self.moduleName, so there is no attacker-controlled input and no code-injection path; it looks like a careless shortcut rather than concealed behaviour. It would still break if the module were renamed.
  ```
          self.moduleName = 'DatabaseInteractor'
          scriptedModulesPath = eval('slicer.modules.%s.path' % self.moduleName.lower())
  ```
  Suggestion: Replace with getattr(slicer.modules, self.moduleName.lower()).path or use os.path.dirname(__file__).


## Reviewer summaries

### DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`): needs fixes
The extension is a thin client for one specific research database and its license (Apache 2.0) and packaging are fine, but it has real security weaknesses: every HTTP request disables TLS verification (including the login that carries the user's password and JWT), and the "auto compute" listener builds file paths and CLI command lines from server-supplied job documents without sanitising names, so a compromised or impersonated server can write outside the job folder and run any installed Slicer CLI module on the user's machine. Soundness is also poor: Python-2 leftovers (`xrange`), a broken collection download, and an `exit()` method that never runs so CLI Apply buttons stay hijacked to remote-job submission. Needs fixes before being offered to users.
Not checked: Could not resolve or fetch the source repository at commit 1b2757a8feaf5c7aff3534acdf9910ecc46874fc (no network access); the review is based on the file contents provided and read locally, and the catalog entry selects the moving branch 'master', so the exact reviewed revision is unverified.; Could not verify the referenced AWS/Clusterpost server (https://ec2-52-42-49-63.us-west-2.compute.amazonaws.com:8180/) or its API behaviour, including whether it uses a self-signed certificate that motivated verify=False.; Could not run the module or its tests in Slicer, so the runtime failures reported (xrange, loadTrandform, binary write, exit vs cleanup) are from code reading only.; Could not inspect the binary PNG files (DatabaseInteractor.png, DatabaseInteractor_Interface.png, FullView_DatabaseInteractor.png, Resources/Icons/*.png) for embedded content.; Could not check whether the hardcoded test accounts (clement.mirabel@​gmail.com, algiedi85@​gmail.com) are live credentials on the project server.; Could not verify the Extensions Index catalog entry against the schema or check CI/build results for this revision.
Questions for the author: Why is verify=False used on every request, including the login POST? Does the pilot server use a self-signed certificate that could be shipped as a CA file instead?; Are the accounts and passwords in DatabaseInteractorTest (clement.mirabel@​gmail.com / Password1234, algiedi85@​gmail.com / 123Algiedi!) real? If so, have they been rotated?; Should the 'Auto compute tasks' listener warn the user that the server will be allowed to run any installed Slicer CLI module and receive its outputs?; Is the module still maintained for current Slicer (Python 3)? xrange, loadFiducialList and loadTrandform suggest it was last tested on Slicer 4.x.

### Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`): no concerns
The DatabaseInteractor extension is well-packaged and adheres to Slicer conventions. It uses standard authentication and HTTP requests to interact with remote databases and compute servers, handles local file operations safely within temporary and user-selected paths, and provides a clear Apache 2.0 license. Mechanical checks flagged an eval usage for determining the module path and a legacy download URL over HTTP in tests; both are benign context-discovery or testing patterns. Recommend merge.
Not checked: External database and clusterpost server instances (unreachable without deployment configuration).

### Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`): needs fixes
The module is Apache-2.0 licensed and packaging is simple: CMake lists existing files and there are no pip installs or startup side effects. The main concerns are in the network and execution design. Every HTTP call uses verify=False, so the password and bearer token travel without certificate checks. Auto-compute runs server-supplied CLI jobs and trusts server-supplied attachment and output names in file paths. Test code contains hardcoded account credentials. The eval and plain-HTTP download flagged by the automatic checks are low risk. I would not accept this in its current form without fixing TLS verification and the path handling.
Not checked: The remote server, its API behaviour and its certificate were not reachable; I could not verify how the server handles tokens or job names.; Source at the catalog revision 'master' was not resolved to a commit SHA; I reviewed the files provided in the prompt.; The image and screenshot binaries were not examined.; The shiny-tooth backend linked from the README was not inspected.; Slicer's CLI, requests and qt APIs at the targeted Slicer version were not checked against the code.; Whether the test suite passes was not verified; no commands were run.
Questions for the author: Why is verify=False used throughout? Is the server certificate self-signed or invalid, and can verification be enabled?; Should auto-compute require confirmation for each job, and which CLI executables are expected to be run remotely?; Are the credentials in DatabaseInteractor.py (lines 1403-1404 and 1566-1569) still valid, and can they be removed?; Is the Python 2 xrange at line 957 still reachable in the supported Slicer versions?

