# AI review: ConnectToSupervisely

> **AI-generated review, not yet checked by a maintainer.** Several AI models (listed below) read this extension's source as text; nothing was run. Findings can be wrong. Quotes were checked automatically against the source; anything marked *unverified* may be invented. A Slicer maintainer's verdict, when there is one, is shown on the dashboard.

- Source: https://github.com/supervisely-ecosystem/SlicerConnectToSupervisely at commit `5280d7a007948ac0486b57edaf55aefdb6479c6a`
- Context: Extensions Index catalog entry
- Panel: full (Claude Sonnet 5.5 (`anthropic/claude-sonnet-5.5`), GPT-6.1 Terra (`openai/gpt-6.1-terra`), Gemini 4 Argon (`google/gemini-4-argon`))
- Reviewed 2026-12-03T21:56:07Z; cost $0.85

## Overall

| Criterion | claude | gemini | gpt |
|---|---|---|---|
| safety | minor | ok | blocking |
| environment | concern | concern | blocking |
| packaging | ok | ok | unknown |
| license | ok | ok | unknown |
| soundness | minor | minor | concern |
| utility | ok | ok | ok |
| **overall** | needs fixes | minor issues | needs fixes |

## What each reviewer says the extension does

- **claude**: Two scripted modules (Labeling Jobs Annotating and Reviewing) connect 3D Slicer to a Supervisely server. Users log in, download volumes and 3D mask annotations from labeling jobs, edit them as Slicer segmentations, and upload the changes and review statuses back.
- **gemini**: ConnectToSupervisely integrates 3D Slicer with the Supervisely computer vision platform so that annotators and reviewers can download volumetric datasets, create or edit 3D mask segmentations and volume tags, and manage Labeling Jobs directly within Slicer. It provides two scripted modules: Supervisely Labeling Jobs Annotating (for annotators) and Supervisely Labeling Jobs Reviewing (for reviewers).
- **gpt**: ConnectToSupervisely connects 3D Slicer to Supervisely labeling jobs for annotators and reviewers. It downloads volumes and annotations, supports editing in Slicer, and synchronizes results with the selected Supervisely server.

## Disagreements (start here)

### D1. Autosave can overwrite newer server annotations with stale local masks
single; category safety; raised by gpt; outcome after cross-examination: **real, minor (2 of 2)**
- **gpt** (blocking, high confidence, quote verified, other lines) [`ConnectToSupervisely/moduleLib/baseLogic.py:359`](https://github.com/supervisely-ecosystem/SlicerConnectToSupervisely/blob/5280d7a007948ac0486b57edaf55aefdb6479c6a/ConnectToSupervisely/moduleLib/baseLogic.py#L359): Every existing mask is uploaded, not just changed masks. When another user changes a server annotation after this user downloads it, changing volumes with the default autosave enabled uploads the stale local mask and can overwrite that newer work, even if the local mask was never edited. This contradicts README.md's statement that only modified annotation objects overwrite the server.
  ```
          for segmentation in self.volume.segmentations:
              for segment in segmentation.segments:
                  if not segment.delete:
                      if segment.maskKey:
                          # Create 3D Mmask figure and upload to project on server
                          mask_uuid = UUID(segment.maskKey)
  ```
  Suggestion: Track actual local changes and use server revision checks or conflict detection before overwriting masks; present conflicts to the user.
- gpt on re-check: **real: yes, blocking**: Default autosave is checked (ConnectToSupervisely/Resources/UI/labelingJobsAnnotating.ui:819-830: '<widget class="QCheckBox" name="autoSaveVolume">' and '<bool>true</bool>'). On volume change the code calls save and upload (ConnectToSupervisely/labelingJobsAnnotating.py:245-252: 'self.logic.saveAnnotations()' / 'self.logic.uploadAnnObjectChangesToServer()'). It uploads every non-deleted existing mask by its server UUID, with no changed check or concurrency check (ConnectToSupervisely/moduleLib/baseLogic.py:406-414: 'if segment.maskKey:' and 'self.api.volume.figure.upload_sf_geometries('). Thus intervening server edits can be replaced with the stale local geometry; README.md:103 promises 'only the modified annotation objects in 3D Slicer' overwrite server objects. The external SDK and server implementation were not available for independent verification of their update semantics.
- gemini on re-check: **real: yes, minor**: In ConnectToSupervisely/moduleLib/baseLogic.py:356-371 (saveAnnotations) and 406-415 (uploadAnnObjectChangesToServer), every non-deleted segment is saved to disk (unless skipped by segment status) and uploaded via upload_sf_geometries without tracking whether the segment was actually modified in Slicer, unlike README.md:103 which says only modified annotation objects overwrite the server. However, under the review policy, this is an ordinary synchronization/correctness bug rather than a blocking safety vulnerability.

### D2. Job changes and disconnect recursively remove the local project directory
severity dispute; category safety; raised by claude, gpt; outcome after cross-examination: **real, minor (2 of 2)**
- **claude** (minor, low confidence, quote verified) [`ConnectToSupervisely/moduleLib/baseLogic.py:707`](https://github.com/supervisely-ecosystem/SlicerConnectToSupervisely/blob/5280d7a007948ac0486b57edaf55aefdb6479c6a/ConnectToSupervisely/moduleLib/baseLogic.py#L707): clear() calls removeLocalData, which deletes the whole project folder under the working directory whenever the team or job is changed or the user disconnects. The folder is only a numeric project-ID subfolder, so the risk is limited. Local edits that were not uploaded are lost without a prompt in some paths, for example when a different job is selected and no volume is loaded.
  ```
  if self.savePath and os.path.exists(self.savePath):
              remove_dir(self.savePath)
              self.savePath = None
  ```
  Suggestion: Warn when local changes exist that have not been uploaded before deleting them.
- **gpt** (blocking, high confidence, quote verified, other lines) [`ConnectToSupervisely/moduleLib/baseLogic.py:90`](https://github.com/supervisely-ecosystem/SlicerConnectToSupervisely/blob/5280d7a007948ac0486b57edaf55aefdb6479c6a/ConnectToSupervisely/moduleLib/baseLogic.py#L90): The shared clear() helper calls this function on team/job changes and disconnect. A user who has placed additional files or unsynchronized work under the working directory's project-ID folder can lose them when that entire folder is removed; the prompt on job change asks about uploading the current volume, not deleting the directory, and disconnect has no such prompt. The overwrite confirmation in downloadData does not cover these later deletion actions.
  ```
      @log_method_call
      def removeLocalData(self) -> None:
  
          if self.savePath and os.path.exists(self.savePath):
              remove_dir(self.savePath)
              self.savePath = None
  ```
  Suggestion: Use an extension-owned temporary cache and remove only tracked files, or explicitly identify the directory and obtain confirmation before recursive deletion.
- gpt on re-check: **real: yes, blocking**: ConnectToSupervisely/moduleLib/baseLogic.py:705-709 says 'if self.savePath and os.path.exists(self.savePath):' followed by 'remove_dir(self.savePath)'; utils.py:247-249 calls it from clear(). Job selection calls clear after a save prompt only if a volume exists (labelingJobsAnnotating.py:190-198: 'if self.logic.volume and SuperviselyDialog(text, type="confirm"):' / 'clear(self.logic)'); disconnect calls clear without that prompt (baseLogic.py:147-152). Particularly, downloadData sets savePath before asking whether to overwrite and returns False on refusal (baseLogic.py:227-241: 'self.savePath = os.path.join(self.workingDir, f"{self.activeJob.project_id}")' and 'return False'); a subsequent clear can delete the very existing directory the user declined to overwrite. Arbitrary files or unsynchronized edits within that directory are at risk. The external remove_dir implementation was not available.
- gemini on re-check: **real: yes, minor**: In ConnectToSupervisely/moduleLib/baseLogic.py:227 and 705-709, self.savePath is set to os.path.join(self.workingDir, f'{self.activeJob.project_id}') and removeLocalData() calls remove_dir(self.savePath) whenever clear() is called (on disconnect, team/job change, or submit). Because self.savePath is strictly an extension-managed numeric project_id subdirectory inside the working directory, cleaning up this cache directory is limited in scope; losing unsaved/un-uploaded local edits when switching jobs without a loaded volume is a minor usability/data-loss issue, not a blocking safety flaw.

### D3. Normal job navigation clears unrelated unsaved Slicer scene data
single; category safety; raised by gpt; outcome after cross-examination: **real, minor (2 of 2)**
- **gpt** (blocking, high confidence, quote verified) [`ConnectToSupervisely/moduleLib/utils.py:240`](https://github.com/supervisely-ecosystem/SlicerConnectToSupervisely/blob/5280d7a007948ac0486b57edaf55aefdb6479c6a/ConnectToSupervisely/moduleLib/utils.py#L240): clear() calls slicer.mrmlScene.Clear() at line 247, and both modules call it on team/job selection; loadVolumes also calls it when selecting a volume. If the scene contains unrelated unsaved volumes or segmentations, these actions remove them without a warning or opportunity to save. The save prompt on team/job changes refers only to the current Supervisely volume.
  ```
  def clear(logic, local_data: bool = True):
      """Clears the scene and removes local data
  
      Args:
          logic: BaseLogic instance
  ```
  Suggestion: Remove only nodes owned by this extension, or ask for explicit confirmation and offer to preserve the existing scene before clearing it.
- gpt on re-check: **real: yes, blocking**: ConnectToSupervisely/moduleLib/utils.py:240-249: 'slicer.mrmlScene.Clear()' is unconditional, even when local_data=False. baseLogic.py:269-271 invokes 'clear(self, local_data=False)' on volume load; labelingJobsAnnotating.py:185-198 invokes 'clear(self.logic)' on job selection, and the reviewing module does likewise at 188-201. No scene-wide save prompt precedes these calls; the job prompt only asks 'Do you want to save changes before select another job?'. Unrelated unsaved scene nodes can be discarded without warning.
- gemini on re-check: **real: yes, minor**: In ConnectToSupervisely/moduleLib/utils.py:240-247, clear() calls slicer.mrmlScene.Clear(), which is invoked on team/job selection, volume loading (ConnectToSupervisely/moduleLib/baseLogic.py:271), disconnect (line 152), and module cleanup (ConnectToSupervisely/labelingJobsAnnotating.py:149). Calling mrmlScene.Clear() without checking or warning about unrelated unsaved nodes in the scene can discard a user's unrelated work in the current Slicer session, though deprecated methods in baseLogic.py:340-354 show the author deliberately switched to mrmlScene.Clear(). This is a real soundness/usability concern (minor/major), not a blocking safety vulnerability.

### D4. Opening a module installs dependencies without a cancellable consent step
single; category environment; raised by gpt; outcome after cross-examination: **real, major (2 of 2)**
- **gpt** (blocking, high confidence, quote verified, other lines) [`ConnectToSupervisely/moduleLib/utils.py:85`](https://github.com/supervisely-ecosystem/SlicerConnectToSupervisely/blob/5280d7a007948ac0486b57edaf55aefdb6479c6a/ConnectToSupervisely/moduleLib/utils.py#L85): Both widget setup methods call import_supervisely when first opened. The dialog has only an OK button and installation and restart follow regardless, so users cannot decline. Further, install_supervisely installs missing direct requirements with normal pip dependency resolution, which can upgrade or downgrade already-installed transitive packages despite the dialog's assurance; this can affect other extensions.
  ```
          SuperviselyDialog(
              f"""
  This module requires Python package <a href='https://pypi.org/project/supervisely/'>Supervisely</a> {state}.
  It will be installed automatically now. Packages already installed in 3D Slicer are not changed.
  
  3D Slicer will be restarted after installation.
  ```
  Suggestion: Ask for affirmative, cancellable consent before installing or restarting, and constrain or isolate the full dependency resolution so existing Slicer packages are not changed.
- gpt on re-check: **real: yes, major**: ConnectToSupervisely/labelingJobsAnnotating.py:74-79 and labelingJobsReviewing.py:74-80 call 'import_supervisely(self)' during setup. utils.py:197-208 shows 'type="info"', then unconditional 'install_supervisely()' and 'slicer.util.restart()'; ui.py:142-153 gives an info dialog only an 'OK' button, not a cancellation decision. utils.py:163-167 installs the SDK with '--no-deps' but missing direct requirements with normal pip resolution, so transitive dependencies can alter shared installed packages despite the assurance. Actual changes depend on external package metadata and existing environment; opening a module is not import/startup installation for all Slicer users.
- gemini on re-check: **real: yes, major**: In ConnectToSupervisely/moduleLib/utils.py:179-218, import_supervisely() is called during widget setup() when the user opens either module. It shows an 'info' SuperviselyDialog (which only has an OK button, no Cancel) and immediately calls install_supervisely() and slicer.util.restart(). Furthermore, while supervisely==6.74.48 is installed with --no-deps and direct requirements already present are skipped (lines 138-140, 163), missing direct requirements are installed via slicer.util.pip_install without --no-deps (line 167), which allows pip to install or upgrade transitive dependencies in Slicer's shared environment. Under the review policy, installing large dependencies without user confirmation and modifying Slicer's shared Python environment (including pulling in packages like opencv-python if not already installed) is a major environment issue.

### D5. Disconnect leaves the remembered account token on disk
single; category safety; raised by gpt; outcome after cross-examination: **real, minor (2 of 2)**
- **gpt** (major, high confidence, quote verified) [`ConnectToSupervisely/moduleLib/baseLogic.py:147`](https://github.com/supervisely-ecosystem/SlicerConnectToSupervisely/blob/5280d7a007948ac0486b57edaf55aefdb6479c6a/ConnectToSupervisely/moduleLib/baseLogic.py#L147): README.md says Remember login stores the server address and account token in the .env file. Disconnect clears the login flag and name but does not remove the stored token, so a person with access to that profile or a later process reading the file can retain account access after the user believes they have disconnected.
  ```
              self.ui.rememberLogin.enabled = True
              dotenv.set_key(ENV_FILE_PATH, "KEEP_LOGGED", "False")
              dotenv.unset_key(ENV_FILE_PATH, "LOGIN_NAME")
              self.api = None
              self._deactivateTeamSelection()
              clear(self)
  ```
  Suggestion: Remove or revoke the saved credential on disconnect and use an OS credential store where available; clearly explain any remaining local credential.
- gpt on re-check: **real: yes, major**: README.md:137-139 states 'the account token received at the first login is saved to a `.env` file'; baseLogic.py:147-152 clears 'KEEP_LOGGED' and 'LOGIN_NAME' on disconnect but does not remove a token or server address. The same branch resets the Remember login checkbox at baseLogic.py:138. A persisted credential can therefore remain accessible to someone or a process able to read the profile after disconnect; no token revocation is shown. Initial storage was explicitly opted into, and exact SDK storage and file permissions were not independently verified.
- gemini on re-check: **real: yes, minor**: In ConnectToSupervisely/moduleLib/baseLogic.py:157-163, Api.from_credentials(..., override=self.ui.rememberLogin.isChecked(), env_file=ENV_FILE_PATH) writes credentials/token to ~/supervisely_slicer.env when override is True. On Disconnect (lines 129-153), the code sets KEEP_LOGGED to 'False' and unsets LOGIN_NAME, and in configureUI() (line 95) dotenv.load_dotenv(ENV_FILE_PATH, override=True) loads all variables from ENV_FILE_PATH into os.environ even when KEEP_LOGGED is False. Thus the token remains on disk in ~/supervisely_slicer.env and is loaded into process environment variables after disconnecting. This is a minor security hygiene issue on a local user profile.

### D6. SDK and dependencies are pip-installed on first module open without a way to decline, then Slicer is force-restarted
single; category environment; raised by claude; outcome after cross-examination: **real, major (2 of 2)**
- **claude** (major, medium confidence, quote verified, other lines) [`ConnectToSupervisely/moduleLib/utils.py:200`](https://github.com/supervisely-ecosystem/SlicerConnectToSupervisely/blob/5280d7a007948ac0486b57edaf55aefdb6479c6a/ConnectToSupervisely/moduleLib/utils.py#L200): Opening either module triggers pip installs into Slicer's shared Python. The dialog is of type 'info' with only an OK button, so the user cannot cancel. The SDK is installed with --no-deps. Its requirements that are missing are then installed with ordinary dependency resolution, and that pulls in transitive packages and can be large. Slicer is restarted straight afterwards, and a restart also follows a failed install. Any unsaved scene data is lost, and a persistent failure repeats the restart each time the module is opened. Whether the SDK's requirements include non-headless opencv-python (bundles its own Qt libs) was not verified.
  ```
  It will be installed automatically now. Packages already installed in 3D Slicer are not changed.
  
  3D Slicer will be restarted after installation.
  ```
  Suggestion: Use a confirm dialog with Cancel that states the approximate download size and the packages involved. Check for unsaved scene changes before restarting, or ask the user to restart manually. Confirm the SDK's requirements avoid opencv-python, PyQt and a pip vtk, using the headless variants where needed.
- gpt on re-check: **real: yes, major**: utils.py:189-217 installs and requests restart after the informational dialog, and also requests restart on an install exception: 'install_supervisely()' / 'slicer.util.restart()' and later 'slicer.util.restart()'. ui.py:142-153 shows the info dialog has only 'OK'. utils.py:163-167 applies '--no-deps' only to the SDK, not missing requirements. Subsequent openings can repeat the attempt if installation remains incomplete. The dialog announces the restart, but no cancel path is provided. Whether Slicer's restart itself prompts for unsaved work and the exact dependency sizes/content were not verified; do not assert guaranteed scene loss.
- gemini on re-check: **real: yes, major**: In ConnectToSupervisely/moduleLib/utils.py:189-218, opening either module when supervisely==6.74.48 or any of its requirements is missing displays an info dialog with only an OK button, runs install_supervisely(), and unconditionally calls slicer.util.restart() both on success (line 208) and in the except block on failure (line 217). A user with unsaved work in Slicer who opens the module cannot cancel the installation or the immediate restart.

### D7. Status-filtered segments are still included in server uploads
single; category soundness; raised by gpt; outcome after cross-examination: **real, major (2 of 2)**
- **gpt** (major, high confidence, quote verified) [`ConnectToSupervisely/moduleLib/baseLogic.py:363`](https://github.com/supervisely-ecosystem/SlicerConnectToSupervisely/blob/5280d7a007948ac0486b57edaf55aefdb6479c6a/ConnectToSupervisely/moduleLib/baseLogic.py#L363): When status checking is enabled, this skips unsaved or declined segments, but the subsequent uploadAnnObjectChangesToServer iterates all non-deleted segments regardless. Existing skipped segments upload their older disk masks, while a new skipped segment may have no path and cause an error after other uploads have already succeeded.
  ```
                      if not segment.delete:
                          if self.skipSegmentStatusCheck:
                              segment.save(segmentation.maskDir)
                          else:
                              status = logic.GetSegmentStatus(segment.segment)
                              if status == slicer.vtkSlicerSegmentationsModuleLogic.Completed:
  ```
  Suggestion: Have saveAnnotations return the exact set of successfully saved segments and restrict uploads to that set; handle partial failures explicitly.
- gpt on re-check: **real: yes, major**: baseLogic.py:363-371 saves completed segments or asks about in-progress segments, but baseLogic.py:406-419 subsequently uploads every non-deleted segment: 'if not segment.delete:' and 'new_figure = Mask3D.create_from_file(segment.path)'. segmentation.py:99-106 only saves when the in-progress prompt is accepted, while lines 9-20 and 247-259 show a newly populated segment can have 'self.path = path' with the default None. A skipped existing segment can upload its older file; a skipped new one may error after earlier uploads have succeeded. This is a significant workflow correctness issue, not a separate admission blocker.
- gemini on re-check: **real: yes, major**: In ConnectToSupervisely/moduleLib/baseLogic.py:356-371, saveAnnotations() checks segment status when self.skipSegmentStatusCheck is False and only writes Completed segments (or confirmed InProgress segments) to disk via segment.save(). However, uploadAnnObjectChangesToServer() (lines 406-423) iterates over all non-deleted segments regardless of status: existing segments with segment.maskKey re-upload their previous file on disk, and newly created segments that were not saved have segment.path == None, causing Mask3D.create_from_file(segment.path) to fail.

### D8. Unconditional package installation, automatic restart, and transitive dependency risks (including opencv-python) on module setup
partial; category environment; raised by claude, gemini; outcome after cross-examination: **real, major (2 of 2)**
- **claude** (minor, low confidence, quote verified) [`ConnectToSupervisely/moduleLib/utils.py:163`](https://github.com/supervisely-ecosystem/SlicerConnectToSupervisely/blob/5280d7a007948ac0486b57edaf55aefdb6479c6a/ConnectToSupervisely/moduleLib/utils.py#L163): Missing requirements are installed with their version specifiers. Pip may upgrade or downgrade shared packages that those new requirements depend on. The 'restore libraries' feature then reinstalls arbitrary packages to recorded versions through pip_install and uninstalls supervisely, which is fragile. The backup file is written into the user's home directory.
  ```
  slicer.util.pip_install(f"--no-deps supervisely=={SUPERVISELY_VERSION}")
              importlib.invalidate_caches()
          missing = get_missing_requirements()
          if missing:
              slicer.util.pip_install(" ".join(shlex.quote(r) for r in missing))
  ```
  Suggestion: Install the missing requirements with constraints that pin the versions Slicer bundles (numpy, scipy, SimpleITK and similar) so pip cannot change them. Document the packages that get installed.
- **gemini** (major, high confidence, quote verified) [`ConnectToSupervisely/moduleLib/utils.py:165`](https://github.com/supervisely-ecosystem/SlicerConnectToSupervisely/blob/5280d7a007948ac0486b57edaf55aefdb6479c6a/ConnectToSupervisely/moduleLib/utils.py#L165): When the user opens either module in this extension, `import_supervisely()` displays an informational dialog ("OK" button only, no Cancel option) and immediately runs `install_supervisely()`, followed by `slicer.util.restart()`. Although `supervisely==6.74.48` is installed with `--no-deps` and `get_missing_requirements()` skips direct dependencies of `supervisely` that are already installed in Slicer, `slicer.util.pip_install` is invoked without `--no-deps` for all missing direct requirements. Furthermore, `supervisely` has a very large dependency tree including `opencv-python` (non-headless, which bundles Qt binaries that can conflict with Slicer's Qt), and transitive dependencies of missing packages can upgrade or downgrade Slicer-bundled packages (such as `numpy`, `requests`, `urllib3`, or `pillow`). In addition, if installation fails in `import_supervisely()`, the exception handler calls `slicer.util.restart()`, which can trap the user in an infinite restart loop if the module is set as the startup module.
  ```
              missing = get_missing_requirements()
              if missing:
                  slicer.util.pip_install(" ".join(shlex.quote(r) for r in missing))
  ```
  Suggestion: Prompt the user with a confirmation dialog (`confirm` rather than `info`) before installing packages or restarting Slicer, do not automatically restart Slicer on installation failure, and filter out or replace `opencv-python` with `opencv-python-headless` (and avoid upgrading already-installed transitive packages) when installing missing requirements.
- gpt on re-check: **real: yes, major**: utils.py:163-167: 'slicer.util.pip_install(f"--no-deps supervisely=={SUPERVISELY_VERSION}")' then 'slicer.util.pip_install(" ".join(shlex.quote(r) for r in missing))'; ordinary resolution of missing requirements may modify already installed transitive dependencies. utils.py:197-208 and ui.py:142-153 show the non-cancellable info dialog and subsequent restart; utils.py:73-108 restores recorded package versions after confirmation, and utils.py:10 locates the record in the home directory. Installation is conditional on version mismatch or missing requirements, not unconditional on every opening. The repository does not provide the external SDK's dependency metadata, so actual installation of non-headless opencv-python is unverified.
- gemini on re-check: **real: yes, major**: In ConnectToSupervisely/moduleLib/utils.py:122-176, install_supervisely() installs supervisely==6.74.48 with --no-deps and then installs all missing direct requirements with normal pip dependency resolution (line 167). The code itself anticipates that transitive packages already installed in Slicer might be altered by pip, which is why lines 169-176 record changed packages in ~/supervisely_slicer_installed_packages.json and provide restore_libraries(). In addition, if a package like opencv-python is not installed, get_missing_requirements() will include it directly from supervisely's metadata.

### D9. Rating of safety
rating dispute; category safety; raised by claude, gemini, gpt; outcome after cross-examination: **settled by the findings: minor (blocking, minor)**
Ratings: claude minor, gemini ok, gpt blocking
- gpt on re-check: **rating blocking**: Safety is blocking because concrete data-loss paths are present: utils.py:247-249 uses 'slicer.mrmlScene.Clear()' and calls 'logic.removeLocalData()'; baseLogic.py:227-241 sets the project path before the overwrite prompt and leaves it set after 'return False', and baseLogic.py:707-708 subsequently calls 'remove_dir(self.savePath)'. Stale server annotation overwrite is another risk (baseLogic.py:406-414). I inspected these paths and their callers, not the external server or SDK implementation.
- gemini on re-check: **rating minor**: Checked ConnectToSupervisely/moduleLib/baseLogic.py, utils.py, segmentation.py, labelingJobsAnnotating.py, and labelingJobsReviewing.py. There is no malicious behavior, unauthorized telemetry, or unsafe code execution. The safety-related findings—leaving the API token in ~/supervisely_slicer.env on disconnect (baseLogic.py:148-149), deleting the project cache folder on job change/disconnect (baseLogic.py:705-709), and clearing the MRML scene with slicer.mrmlScene.Clear() (utils.py:247)—are real behaviors, but none constitutes a blocking security vulnerability under the review policy. A 'minor' rating for safety accurately reflects these points.


## Findings from some reviewers

### API credentials stored in plaintext file in home directory and retained after Disconnect
minor; safety; raised by gemini
- **gemini** (minor, high confidence, quote verified) [`ConnectToSupervisely/moduleLib/baseLogic.py:47`](https://github.com/supervisely-ecosystem/SlicerConnectToSupervisely/blob/5280d7a007948ac0486b57edaf55aefdb6479c6a/ConnectToSupervisely/moduleLib/baseLogic.py#L47): When a user logs in with "Remember login" checked, `Api.from_credentials(..., env_file=ENV_FILE_PATH)` stores the Supervisely API token/credentials in `~/supervisely_slicer.env` with default file permissions and does not remove `SERVER_ADDRESS` or `API_TOKEN` from the file when the user clicks "Disconnect" (which only sets `KEEP_LOGGED=False` and unsets `LOGIN_NAME`). On shared or multi-user systems, default permissions may allow other local users to read the file, and disconnecting does not clear the stored token from disk.
  ```
  ENV_FILE_PATH = os.path.join(Path.home(), "supervisely_slicer.env")
  ```
  Suggestion: Restrict permissions on `supervisely_slicer.env` (e.g., `os.chmod(ENV_FILE_PATH, 0o600)`) or use `qt.QSettings` / system keyring, and unset the stored API token when the user clicks Disconnect.

### Login token and credentials state cached in an unprotected home-directory .env file
minor; safety; raised by claude
- **claude** (minor, medium confidence, quote verified) [`ConnectToSupervisely/moduleLib/baseLogic.py:157`](https://github.com/supervisely-ecosystem/SlicerConnectToSupervisely/blob/5280d7a007948ac0486b57edaf55aefdb6479c6a/ConnectToSupervisely/moduleLib/baseLogic.py#L157): With 'Remember login', Api.from_credentials(override=True, env_file=...) writes the server address and API token to ~/supervisely_slicer.env, which is created with default file permissions. Other local users or processes with read access to the file could reuse the token. The README documents the behavior, but the file is not protected.
  ```
  self.api = Api.from_credentials(
              server_address=self.ui.serverAddress.text,
              login=self.ui.login.text,
              password=self.ui.password.text,
              override=self.ui.rememberLogin.isChecked(),
  ```
  Suggestion: Restrict the file's permissions (0600) and make clear in the UI that the token is stored in plain text.

### UnboundLocalError for numOfSegments in segmentClass.__init__ when segmentationNode is None
minor; soundness; raised by gemini
- **gemini** (minor, high confidence, quote verified) [`ConnectToSupervisely/moduleLib/segmentation.py:29`](https://github.com/supervisely-ecosystem/SlicerConnectToSupervisely/blob/5280d7a007948ac0486b57edaf55aefdb6479c6a/ConnectToSupervisely/moduleLib/segmentation.py#L29): In `segmentClass.__init__`, if `self.path` is provided and `self.segmentationNode` is `None`, the `if not self.segmentationNode:` branch initializes `self.segmentationNode` without defining `numOfSegments`, causing `GetNthSegment(numOfSegments)` on line 38 to raise `UnboundLocalError: local variable 'numOfSegments' referenced before assignment`.
  ```
          if self.path and not self.segment:
              volumeNode = slicer.util.loadLabelVolume(self.path)
              if not self.segmentationNode:
                  self.segmentationNode = slicer.vtkMRMLSegmentationNode()
              else:
                  numOfSegments = self.segmentationNode.GetSegmentation().GetNumberOfSegments()
  ```
  Suggestion: Initialize `numOfSegments = 0` in the `if not self.segmentationNode:` branch (or compute `numOfSegments` before `ImportLabelmapToSegmentationNode` in both branches).

### Widget cleanup() unconditionally clears the entire MRML scene and can raise NameError if dotenv is not installed
minor; soundness; raised by gemini
- **gemini** (minor, high confidence, quote verified) [`ConnectToSupervisely/labelingJobsAnnotating.py:147`](https://github.com/supervisely-ecosystem/SlicerConnectToSupervisely/blob/5280d7a007948ac0486b57edaf55aefdb6479c6a/ConnectToSupervisely/labelingJobsAnnotating.py#L147): In both `labelingJobsAnnotatingWidget.cleanup()` and `labelingJobsReviewingWidget.cleanup()`, if `supervisely` / `dotenv` was not imported (for example, when `ready_to_start` is False), `dotenv` is undefined and calling `cleanup()` raises a `NameError`. Additionally, calling `slicer.mrmlScene.Clear()` inside widget `cleanup()` when reloading or closing modules can unexpectedly wipe the user's entire MRML scene even if they were working with other data in Slicer.
  ```
      def cleanup(self):
          """Called when the application is about to close."""
          slicer.mrmlScene.Clear()
          dotenv.unset_key(ENV_FILE_PATH, "ACTIVE_SLY_MODULE")
  ```
  Suggestion: Check whether `dotenv` is available before calling `dotenv.unset_key`, and avoid unconditionally clearing the entire MRML scene in `cleanup()`.

### Supported Slicer/Python range is narrow and there are no tests
info; utility; raised by claude
- **claude** (info, medium confidence, quote verified) [`README.md:29`](https://github.com/supervisely-ecosystem/SlicerConnectToSupervisely/blob/5280d7a007948ac0486b57edaf55aefdb6479c6a/README.md#L29): The README states support only for Python 3.8–3.9 and Slicer 5.4–5.8.1. The pinned supervisely SDK version may not install on newer Slicer releases, and no automated tests are included.
  ```
  - **Python 3.8** to **3.9**.
  - **3D Slicer 5.4.0** to **5.8.1**.
  ```
  Suggestion: Test against current Slicer, update the stated range, and add basic tests.


## Reviewer summaries

### Claude Sonnet 5.5 (`anthropic/claude-sonnet-5.5`): needs fixes
The source is a straightforward, MIT-licensed client for a user-specified Supervisely server. I found no concealed behavior, telemetry, or unsafe deserialization. The catalog entry is usable: it uses a branch revision, has no build dependencies, and CMake installs all the Python files. The main concern is environment-related. Opening the module pip-installs the pinned supervisely SDK plus any of its requirements that are missing. Only an OK-only info dialog is shown, with no option to decline, and Slicer is then restarted automatically without regard to unsaved work. Credentials are cached in plain text in the home directory. These are fixable, non-blocking issues.
Not checked: Contents of the supervisely 6.74.48 package and its dependency tree on PyPI; The .ui files, icons and the GitHub workflow (.github/workflows/build_installation_files.yml); Runtime behavior inside Slicer and against a real Supervisely server; Whether the 'master' branch head matches the commit named in the review header (5280d7a)
Questions for the author: Which packages does the pinned supervisely 6.74.48 install into Slicer's Python when its requirements are missing, and does that include opencv-python (non-headless)?; Can the first-open install prompt offer Cancel and avoid the forced restart when the scene has unsaved data?; Why does enter() reload the other module through slicer.util.reloadScriptedModule?

### Gemini 4 Argon (`google/gemini-4-argon`): minor issues
ConnectToSupervisely (commit `5280d7a007948ac0486b57edaf55aefdb6479c6a`) provides two scripted modules for annotating and reviewing 3D volumetric labeling jobs on the Supervisely platform. The extension is MIT-licensed, its catalog entry and CMake packaging are valid, and it contains no malicious behavior or unauthorized data transmission. The primary non-blocking concern is in `moduleLib/utils.py`, where opening the module triggers `pip_install` of `supervisely==6.74.48` and its missing requirements without a cancel option, automatically restarts Slicer (even on failure), and can pull in `opencv-python` or transitive dependency updates.

🟢 Recommend merge
Not checked: Full transitive dependency tree of supervisely==6.74.48 on PyPI across all target platforms/Python versions (Slicer 5.9+/Python 3.12 compatibility with supervisely==6.74.48 was not tested at runtime).; Live interaction with a Supervisely server instance.
Questions for the author: Does `supervisely==6.74.48` (and its dependencies) support Python 3.9+ / 3.12 in newer 3D Slicer releases, given that the README states Python 3.8 to 3.9?; Can `install_supervisely()` exclude `opencv-python` (or substitute `opencv-python-headless`) and prompt the user with a confirmation dialog (`Yes`/`No`) before installing packages and restarting Slicer?

### GPT-6.1 Terra (`openai/gpt-6.1-terra`): needs fixes
The inspected source has concrete data-loss paths: it clears unrelated Slicer scene content, deletes project directories without a deletion confirmation, and can overwrite newer server annotations with stale local copies. Dependency installation also lacks a meaningful opt-out and may alter the shared environment. The extension has an MIT license and a tutorial, but the SDK payload and the catalog branch resolution could not be independently verified. 🔴 Do not merge yet: fix the data-loss and installation issues and complete the missing source and dependency verification.
Not checked: The supplied source snapshot is identified by the user as commit 5280d7a007948ac0486b57edaf55aefdb6479c6a; no network or git tools were available to independently resolve that commit or the catalog's moving master branch.; The Supervisely 6.74.48 package, its complete direct and transitive dependency metadata, its license, network behavior, and downloaded payloads were not available for inspection.; No Slicer execution, build, dependency installation, automated tests, catalog schema validation, CI results, or runtime behavior could be checked.; Previous catalog entry and previously reviewed source baseline, submission checklist, and repository maintenance history were not available.

