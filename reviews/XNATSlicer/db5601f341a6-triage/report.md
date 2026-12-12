# AI review: XNATSlicer

> **AI-generated review, not yet checked by a maintainer.** Several AI models (listed below) read this extension's source as text; nothing was run. Findings can be wrong. Quotes were checked automatically against the source; anything marked *unverified* may be invented. A Slicer maintainer's verdict, when there is one, is shown on the dashboard.

- Source: https://github.com/NrgXnat/XNATSlicer.git at commit `db5601f341a69fd74ae817e2f2883e5a7a6113dc`
- Context: Extensions Index catalog entry
- Panel: triage (Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`), Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`), DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`))
- Reviewed 2026-12-07T09:02:53Z; cost $0.08

## Overall

| Criterion | deepseek | flash-lite | haiku |
|---|---|---|---|
| safety | concern | ok | concern |
| environment | concern | ok | ok |
| packaging | minor | ok | concern |
| license | ok | ok | minor |
| soundness | concern | ok | concern |
| utility | minor | ok | minor |
| **overall** | needs fixes | no concerns | incomplete |

## What each reviewer says the extension does

- **deepseek**: XNATSlicer is a Slicer scripted module that lets a user log into any XNAT server from inside Slicer, browse/search projects, subjects and experiments, download images/scenes into Slicer, and upload (save) or delete data on the server. It targets researchers and imaging groups that store data in XNAT repositories.
- **flash-lite**: XNATSlicer is a scripted 3D Slicer extension that provides secure GUI-based data import and export (I/O) with any XNAT server.
- **haiku**: XNATSlicer is a 3D Slicer scripted module that lets users browse, load, save and delete scenes and image sets on XNAT servers from inside Slicer. It targets Slicer users who work with XNAT hosts, and is listed under the Remote category.

## Disagreements (start here)

### D1. Downloaded archive extracted and existing directory rmtree'd at a path derived from server-supplied URIs
single; category safety; raised by deepseek; outcome after cross-examination: **not re-checked**
- **deepseek** (major, medium confidence, quote partly verified) [`XNATSlicer/XnatSlicerLib/io/Loader.py:98`](https://github.com/NrgXnat/XNATSlicer/blob/db5601f341a69fd74ae817e2f2883e5a7a6113dc/XNATSlicer/XnatSlicerLib/io/Loader.py#L98): Loader_Images builds self._dst from file URIs returned by the XNAT server (Loader.py:247 `self._dst = self._dstBase + fileDirs[0] + '.zip'`), and extractDst then recursively deletes that derived directory and unpacks the downloaded zip into it via MokaUtils.file.extractAllFiles (Loader.py:118). If a server (or a malicious/compromised XNAT instance the user is told to log into) returns names containing '..' or absolute paths, the rmtree target and the extraction target can escape the module cache and delete or overwrite unrelated user files. I did not verify whether upstream code sanitises these URIs, nor did I read MokaUtils.file.extractAllFiles, so zip-slip behaviour of the extractor is unconfirmed.
  ```
          self.extractPath = os.path.join(os.path.dirname(self._dst), 
                              os.path.splitext(os.path.basename(prevDst))[0])
          if os.path.exists(self.extractPath): 
              try:
                  shutil.rmtree(os.path.normpath(self.extractPath))
  ```
  Suggestion: Normalise and confine both paths with os.path.realpath and verify they stay under XnatSlicerGlobals.LOCAL_URIS['downloads'] before rmtree/extract; reject or sanitise URI components containing '..' or path separators, and use a safe extraction routine that validates each member path.

### D2. Module import appends many generic directories to the global sys.path
single; category environment; raised by deepseek; outcome after cross-examination: **not re-checked**
- **deepseek** (major, high confidence, quote verified) [`XNATSlicer/XnatSlicer.py:30`](https://github.com/NrgXnat/XNATSlicer/blob/db5601f341a69fd74ae817e2f2883e5a7a6113dc/XNATSlicer/XnatSlicer.py#L30): Scripted modules are imported at Slicer startup, so this runs for every user who installs the extension, even if they never open XNATSlicer. The appended directories expose top-level module names such as 'View', 'Settings', 'Timer', 'Error', 'Popup', 'Buttons', 'Loader', 'io', 'ui' and 'utils' to the whole Slicer Python process, which can shadow or be shadowed by other extensions' modules and produce hard-to-diagnose import failures. Note also that 'ext/urllib3' (line 35) does not exist in the repository.
  ```
  LIB_PATH = os.path.join(MODULE_PATH, "XnatSlicerLib")
  sys.path.append(LIB_PATH)
  sys.path.append(os.path.join(MODULE_PATH, 'Testing'))
  sys.path.append(os.path.join(LIB_PATH, 'ext/Xnat'))
  sys.path.append(os.path.join(LIB_PATH, 'ext/MokaUtils'))
  ```
  Suggestion: Use package-relative imports (make XnatSlicerLib a package with __init__.py files) or insert paths only inside the functions that need them, and remove the nonexistent ext/urllib3 entry.

### D3. Settings, cache and downloads are written inside the extension install directory
single; category soundness; raised by deepseek; outcome after cross-examination: **not re-checked**
- **deepseek** (major, high confidence, quote partly verified) [`XNATSlicer/XnatSlicerLib/utils/XnatSlicerGlobals.py:21`](https://github.com/NrgXnat/XNATSlicer/blob/db5601f341a69fd74ae817e2f2883e5a7a6113dc/XNATSlicer/XnatSlicerLib/utils/XnatSlicerGlobals.py#L21): XnatSlicerUtils.constructNecessaryModuleDirectories (XnatSlicerUtils.py:56-63) creates these directories at widget construction. On a system-wide Slicer install the extension directory is typically not writable, so login/settings and all downloaded patient images fail or land in an unexpected location; on an extension update the whole directory is replaced, silently discarding the user's settings and cached data. Downloaded medical images and the stored username (SettingsFile.py:341) end up in a program directory rather than a user or temporary folder.
  ```
  LIB_URI =  os.path.dirname(os.path.dirname(os.path.abspath( __file__ )))
  ROOT_URI =  os.path.dirname(LIB_URI)
  CACHE_URI =  os.path.join(ROOT_URI, 'Cache')
  LOCAL_URIS = {
      "settings": os.path.join(ROOT_URI, "Settings"),
  ```
  Suggestion: Store settings and cache under slicer.app.userSettingsPath()/slicer.util.tempDirectory() or a user-chosen folder, and keep the install directory read-only.

### D4. `import imp` at module import breaks loading on Python 3.12+
single; category soundness; raised by deepseek; outcome after cross-examination: **not re-checked**
- **deepseek** (major, medium confidence, quote verified) [`XNATSlicer/XnatSlicer.py:13`](https://github.com/NrgXnat/XNATSlicer/blob/db5601f341a69fd74ae817e2f2883e5a7a6113dc/XNATSlicer/XnatSlicer.py#L13): The `imp` module was deprecated in Python 3.4 and removed in Python 3.12. Because this import is at module top level (and is also used in onReload at line 197), the whole XNATSlicer module fails to import on Slicer builds that ship Python 3.12 or newer, so the module silently disappears from the module list for those users.
  ```
  import imp
  ```
  Suggestion: Drop `imp` and use importlib (importlib.util.spec_from_file_location / importlib.reload) in onReload, or simply call the standard ScriptedLoadableModuleWidget reload helper.

### D5. Rating of safety
rating dispute; category safety; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by majority: concern (2 of 3)**
Ratings: deepseek concern, flash-lite ok, haiku concern

### D6. Rating of environment
rating dispute; category environment; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by majority: ok (2 of 3)**
Ratings: deepseek concern, flash-lite ok, haiku ok

### D7. Rating of packaging
rating dispute; category packaging; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by the findings: ok (minor, ok, concern)**
Ratings: deepseek minor, flash-lite ok, haiku concern

### D8. Rating of soundness
rating dispute; category soundness; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by majority: concern (2 of 3)**
Ratings: deepseek concern, flash-lite ok, haiku concern


## Findings from some reviewers

### Buttons.setEnabled iterates dicts and calls setEnabled on them
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`XNATSlicer/XnatSlicerLib/ui/Buttons.py:171`](https://github.com/NrgXnat/XNATSlicer/blob/db5601f341a69fd74ae817e2f2883e5a7a6113dc/XNATSlicer/XnatSlicerLib/ui/Buttons.py#L171): self.buttons maps group names to dictionaries of buttons, so the no-argument branch calls setEnabled on a dict and raises AttributeError. Any code path that enables/disables all buttons at once will fail.
  ```
          else:
              for k,b in self.buttons.items():
                  b.setEnabled(enabled)
  ```
  Suggestion: Iterate the inner dictionaries (for group in self.buttons.values(): for b in group.values(): b.setEnabled(enabled)).

### Catalog pins a moving branch, not a commit
minor; packaging; raised by haiku; **quote not found in source**
- **haiku** (minor, high confidence, quote file not found) [`XNATSlicer.json:1`](https://github.com/NrgXnat/XNATSlicer/blob/db5601f341a69fd74ae817e2f2883e5a7a6113dc/XNATSlicer.json#L1): scm_revision is 'master', so the build fetches whatever is on master at build time. The reviewed source is therefore not fixed, and a later commit could change the code without a catalog update.
  ```
  "scm_revision": "master",
  ```
  Suggestion: Pin scm_revision to a reviewed commit hash.

### Deprecated and fragile reload path using eval and imp
minor; soundness; raised by haiku
- **haiku** (minor, high confidence, quote partly verified) [`XNATSlicer/XnatSlicer.py:197`](https://github.com/NrgXnat/XNATSlicer/blob/db5601f341a69fd74ae817e2f2883e5a7a6113dc/XNATSlicer/XnatSlicer.py#L197): onReload uses imp.load_module and eval on strings built from moduleName (XnatSlicer.py:192-198, 231). imp is removed in Python 3.12, so reload breaks on newer Slicer builds. The eval calls are fed only internal names, so this is a robustness problem, not an injection path.
  ```
  import imp
  ...
  globals()[moduleName] = imp.load_module(
      moduleName, fp, filePath, ('.py', 'r', imp.PY_SOURCE))
  ```
  Suggestion: Replace imp with importlib and avoid eval for attribute lookup.

### Duplicate host-name detection is overwritten on every loop iteration
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`XNATSlicer/XnatSlicerLib/settings/SettingsFile.py:282`](https://github.com/NrgXnat/XNATSlicer/blob/db5601f341a69fd74ae817e2f2883e5a7a6113dc/XNATSlicer/XnatSlicerLib/settings/SettingsFile.py#L282): hostNameFound is reassigned each iteration, so it reflects only the last host in the dictionary. Adding a host whose name already exists can therefore silently overwrite the existing host entry (line 326 `self.database.remove(hostName)`) instead of warning the user, losing that host's stored URL and username.
  ```
        for name in hostDict:
            hostNameFound = True if str(name).lower() == str(hostName).lower() \
                            else False
  ```
  Suggestion: Break out of the loop as soon as a match is found (or use any(...)).

### License terms are split across files and not clearly stated
minor; license; raised by haiku
- **haiku** (minor, medium confidence, quote verified) [`License.txt:1`](https://github.com/NrgXnat/XNATSlicer/blob/db5601f341a69fd74ae817e2f2883e5a7a6113dc/License.txt#L1): License.txt is a BSD-style text, while module headers cite a separate 'XNAT Software License Agreement' and the README names no license. The terms users are bound by are ambiguous. Permission to distribute is not clearly blocked, but the conflict should be resolved.
  ```
  Copyright 2014 Washington University
  All rights reserved.
  Redistribution and use in source and binary forms, with or without modification, are permitted
  ```
  Suggestion: State a single license in the README and headers.

### No tutorial, no working tests, no data-handling disclaimer
minor; utility; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`README.md:27`](https://github.com/NrgXnat/XNATSlicer/blob/db5601f341a69fd74ae817e2f2883e5a7a6113dc/README.md#L27): Users get only a feature list and a link to a wiki page; there is no sample data or walkthrough, the in-module test button is disabled (XnatSlicer.py:479) and the self-test is broken, and nothing warns that credentials are sent to the configured server or that downloaded clinical data is cached locally. This makes the module harder to evaluate and to use safely with real patient data.
  ```
  Tutorials
  --------------
  
  Coming Soon!
  ```
  Suggestion: Add a short tutorial with a public XNAT test server, re-enable a minimal automated test, and document where credentials and downloaded images are stored.

### Plain http hosts accepted; credentials sent as Basic auth
minor; safety; raised by haiku
- **haiku** (minor, medium confidence, quote verified) [`XNATSlicer/XnatSlicerLib/settings/SettingsFile.py:273`](https://github.com/NrgXnat/XNATSlicer/blob/db5601f341a69fd74ae817e2f2883e5a7a6113dc/XNATSlicer/XnatSlicerLib/settings/SettingsFile.py#L273): A host entered without a scheme is given http://, and the username and password are sent as Basic auth on every request (Xnat.py:138-142). On an untrusted network, credentials could be exposed. The entry does not warn the user.
  ```
  if not hostURL.startswith("http://") and \
     not hostURL.startswith("https://"):
      hostURL ="http://" + hostURL
  ```
  Suggestion: Default to https and warn when using http.

### Remote file is deleted before the replacement upload succeeds
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`XNATSlicer/XnatSlicerLib/ext/Xnat/Xnat.py:425`](https://github.com/NrgXnat/XNATSlicer/blob/db5601f341a69fd74ae817e2f2883e5a7a6113dc/XNATSlicer/XnatSlicerLib/ext/Xnat/Xnat.py#L425): putFile deletes the existing object on the XNAT server before uploading the new one and does not check the DELETE response. If the upload then fails (network drop, permission error, wrong URI), the user's previously stored data on the server is gone with no rollback.
  ```
              if delExisting:
                  r = self.__httpsRequest('DELETE', _dst)
  ```
  Suggestion: Upload to a temporary resource name and rename/replace only after a successful PUT, or at least verify the DELETE status and abort on failure.

### Scene observer is added but never removed
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`XNATSlicer/XnatSlicer.py:258`](https://github.com/NrgXnat/XNATSlicer/blob/db5601f341a69fd74ae817e2f2883e5a7a6113dc/XNATSlicer/XnatSlicer.py#L258): There is no corresponding RemoveObserver and no cleanup/exit handler in XnatSlicerWidget. Each module reload or widget re-creation adds another observer on the shared MRML scene, so the scene-close handler runs multiple times and keeps stale widget references alive.
  ```
      def __addObservers(self):
        """
        """
        slicer.mrmlScene.AddObserver(slicer.mrmlScene.EndCloseEvent, 
                                     self.__sceneClosedListener)
  ```
  Suggestion: Store the observer tag and remove it in a cleanup/exit method (or use a vtkObserverManager).

### Self-test registration is dead/broken code
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`XNATSlicer/XnatSlicer.py:115`](https://github.com/NrgXnat/XNATSlicer/blob/db5601f341a69fd74ae817e2f2883e5a7a6113dc/XNATSlicer/XnatSlicer.py#L115): runTest is defined as a local function inside __init__ (line 121) and is never an attribute of the module object, so `self.runTest` raises AttributeError inside the except branch; the test is also never registered when slicer.selfTests already exists. The module therefore has no working self-test entry point.
  ```
          try:
              slicer.selfTests
          except AttributeError:
              slicer.selfTests = {}
              slicer.selfTests['XnatSlicer'] = self.runTest
  ```
  Suggestion: Define runTest as a method of the XnatSlicer class and register it unconditionally, following the current ScriptedLoadableModule template.

### Very old cmake_minimum_required and uninstalled test module
minor; packaging; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`CMakeLists.txt:1`](https://github.com/NrgXnat/XNATSlicer/blob/db5601f341a69fd74ae817e2f2883e5a7a6113dc/CMakeLists.txt#L1): CMake 4.x refuses projects that require compatibility with versions below 3.5, so the extension cannot be configured with a modern CMake. Separately, XNATSlicer/Testing/XnatSlicerTest.py and Testing/__init__.py are not part of MODULE_PYTHON_SCRIPTS (XNATSlicer/CMakeLists.txt:5-53) although XnatSlicer.py:32 adds the Testing directory to sys.path, so the packaged module cannot import its own test class.
  ```
  cmake_minimum_required(VERSION 2.8.9)
  ```
  Suggestion: Raise cmake_minimum_required to at least 3.5 (matching current Slicer extensions) and either install the Testing package or drop the sys.path entry.

### Widget construction collapses the shared Data Probe panel and can raise IndexError
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`XNATSlicer/XnatSlicer.py:992`](https://github.com/NrgXnat/XNATSlicer/blob/db5601f341a69fd74ae817e2f2883e5a7a6113dc/XNATSlicer/XnatSlicer.py#L992): Creating the XNATSlicer widget unchecks the Data Probe collapsible button, changing the UI state of a core Slicer panel for the user; and the unguarded [0] index raises IndexError if the Data Probe widget is absent (e.g. custom layouts or future Slicer versions), which would abort widget construction.
  ```
        dataProbeButton = slicer.util.findChildren(text='Data Probe')[0]
        dataProbeButton.setChecked(False)
  ```
  Suggestion: Remove this side effect, or guard it with a length check and only act on the module's own widgets.

### doNotCache refers to itself instead of a list
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`XNATSlicer/XnatSlicerLib/utils/XnatSlicerUtils.py:214`](https://github.com/NrgXnat/XNATSlicer/blob/db5601f341a69fd74ae817e2f2883e5a7a6113dc/XNATSlicer/XnatSlicerLib/utils/XnatSlicerUtils.py#L214): doNotCache is a staticmethod, not a list, so iterating over it raises TypeError whenever this helper is called; any caller relying on it to skip caching will fail at runtime.
  ```
          fileName = "." + fileName
          for ext in XnatSlicerUtils.doNotCache:
              if fileName.endswith(ext):
                  return True
  ```
  Suggestion: Define a module-level list of non-cacheable extensions and iterate over that.

### getResources returns inside the loop, so only the first resource is reported
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote partly verified) [`XNATSlicer/XnatSlicerLib/ext/Xnat/Xnat.py:341`](https://github.com/NrgXnat/XNATSlicer/blob/db5601f341a69fd74ae817e2f2883e5a7a6113dc/XNATSlicer/XnatSlicerLib/ext/Xnat/Xnat.py#L341): The return is indented inside the for loop, so the function returns after examining the first resource entry. Experiments with several resources (e.g. Slicer, DICOM, secondary) will only ever expose the first one, which can make saved scenes appear missing in the browser.
  ```
              for r in resources:
                  if 'label' in r:
                      resourceNames.append(r['label'])
                  elif 'Name' in r:
                      resourceNames.append(r['Name'])
  
  ```
  Suggestion: Dedent the return so it runs after the loop completes.

### Per-file headers cite a different license than License.txt
info; license; raised by deepseek
- **deepseek** (info, high confidence, quote verified) [`XNATSlicer/XnatSlicer.py:4`](https://github.com/NrgXnat/XNATSlicer/blob/db5601f341a69fd74ae817e2f2883e5a7a6113dc/XNATSlicer/XnatSlicer.py#L4): Every source file declares the 'XNAT Software License Agreement' at a URL that no longer resolves, while the repository ships License.txt (BSD-3-clause style) and Xnat.py carries its own BSD-style notice. Distribution is permitted by License.txt, but the conflicting declarations make the applicable terms ambiguous for downstream packagers.
  ```
  __license__ = "XNAT Software License Agreement " + \
                "(see: http://xnat.org/about/license.php)"
  ```
  Suggestion: State the license consistently (e.g. reference License.txt in the file headers) and keep a single authoritative license text.

### Username persisted in plaintext settings file; password kept only in memory
info; safety; raised by deepseek
- **deepseek** (info, high confidence, quote verified, other lines) [`XNATSlicer/XnatSlicerLib/settings/SettingsFile.py:12`](https://github.com/NrgXnat/XNATSlicer/blob/db5601f341a69fd74ae817e2f2883e5a7a6113dc/XNATSlicer/XnatSlicerLib/settings/SettingsFile.py#L12): The password is not written to disk (good), but the username is stored in a plaintext .ini inside the extension directory (XnatSlicer.py:901-902 setCurrUsername). This is a mild privacy consideration for shared machines rather than a defect, and it is worth documenting.
  ```
            #
            # Set currUser.
            #
            self.database.setValue(SettingsFile.HOST_CURR_USER_TAG, "")
  ```
  Suggestion: Document that the username is stored in plaintext, and consider using slicer.app.userSettingsPath() with restricted permissions.


## Reviewer summaries

### DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`): needs fixes
No malicious or deceptive behavior found: no telemetry, no pip installs, no bundled binaries, and network traffic goes only to the XNAT host the user configures. The main problems are engineering ones: at module import the code appends many generic directories ('ui', 'io', 'utils', 'settings', ...) to sys.path for the whole Slicer process, imports the removed `imp` module, and writes settings/downloads/cache into the extension's own install directory. Downloaded archives are extracted and an existing directory is `shutil.rmtree`d at a path derived from server-supplied URIs without visible validation. Several ordinary bugs (broken duplicate-host check, early return in getResources, remote file deleted before upload). License (BSD-3-clause style) permits distribution. Recommend fixes before merge.
Not checked: Exact source revision: the catalog entry pins scm_revision 'master' (a moving branch), so the code reviewed is the snapshot supplied in this task, not a verified commit; I could not confirm which commit db5601f341a69fd74ae817e2f2883e5a7a6113dc corresponds to.; XNATSlicer/XnatSlicerLib/ext/MokaUtils/MokaUtils.py was not read, so MokaUtils.file.extractAllFiles (zip extraction safety) and MokaUtils.Events are unverified.; XNATSlicer/XnatSlicerLib/ui/View_Tree.py, Workflow_Load.py, Workflow_Save.py, Workflow_Delete.py, Loader_Dicom.py, Loader_Analyze.py, Loader_Mrb.py, ScenePackager.py, SessionManager.py, SlicerUtils.py, SaveDialog.py, FolderMaker.py, NodeDetails.py, SettingsWindow.py and the remaining settings/ui fil; The rest of Xnat.py (lines 560-1567, including __getJson, __httpsRequest, __requests_worker, __getFile_requests) was not read; TLS verification settings and error handling there are unverified.; No build, CMake configure, or runtime test was performed; the extension's ability to load in a current Slicer version was not verified.; The catalog entry's schema validity and the existence of the referenced revision were not checked against the live repository (no network access).
Questions for the author: Are XNAT-returned file/folder names validated before being concatenated into local download/extract paths (Loader.py:247, Loader.py:98-118)?; Is the module expected to work on Slicer builds with Python 3.12+, where `import imp` (XnatSlicer.py:13) no longer exists?; Why are settings and downloaded images stored inside the extension install directory rather than a user-writable location?; Can the catalog entry pin a specific commit instead of the moving 'master' branch so reviewers can track what was reviewed?

### Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`): no concerns
XNATSlicer is a mature and well-structured 3D Slicer extension enabling secure I/O operations with XNAT servers. The repository contains all required catalog metadata, build scripts, Python modules, and license information. Static inspection shows proper adherence to Slicer development guidelines, robust error handling, and no environmental or security hazards. Recommendation: Merge.
Not checked: Exact remote repository commit checkout and dynamic runtime execution in a running Slicer instance (relied on static inspection of repository structure, CMake scripts, and Python modules).

### Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`): incomplete
Reviewed the catalog entry, top-level CMakeLists, the module CMakeLists, License.txt, README.md, and key code paths (XnatSlicer.py, Workflow_Delete, Workflow_Save, Loader, Settings/Login plumbing, parts of Xnat.py and MokaUtils). Found no malicious or concealed behavior. Main concerns: the catalog points at a moving "master" branch, the license is a custom BSD-style XNAT term that is permissive but needs a closer look, the code uses deprecated imp and a rough Python 2 style, and credentials are sent as Basic auth over whatever scheme the user configures (http is accepted by default). I did not finish reviewing Xnat.py, MokaUtils and the Loader subclasses in full, so this is not a complete review.
Not checked: Full contents of Xnat.py, MokaUtils.py, Loader_Dicom/Analyze/Mrb, Workflow_Load.py, LoginMenu.py, View_Tree.py, ScenePackager.py and SlicerUtils.py (only parts were read or searched).; Whether every Python file listed in XNATSlicer/CMakeLists.txt exists, and whether the ext/urllib3 path referenced in XnatSlicer.py:35 exists.; The actual source at scm_revision 'master' was not fetched or resolved; the commit db5601f341a69fd74ae817e2f2883e5a7a6113dc from the task header was not verified.; CI build and load results for Slicer were not available; the module was not run.; The XNAT License Agreement referenced in module headers was not checked at its URL.; No check of whether network traffic, logging or telemetry leaves the machine beyond the configured XNAT host.

