# AI review: SlicerUPS

> **AI-generated review, not yet checked by a maintainer.** Several AI models (listed below) read this extension's source as text; nothing was run. Findings can be wrong. Quotes were checked automatically against the source; anything marked *unverified* may be invented. A Slicer maintainer's verdict, when there is one, is shown on the dashboard.

- Source: https://github.com/clicker71/SlicerUPS.git at commit `da2c172e6a8b3d3ad127629cc12c55f1f36cd564`
- Context: pull request 2456 to the Extensions Index
- Panel: standard (Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`), Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`), DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`), Claude Haiku 5.5, code only (`anthropic/claude-haiku-5.5`))
- Reviewed 2027-01-01T03:48:03Z; cost $0.08

## Overall

| Criterion | deepseek | flash-lite | haiku |
|---|---|---|---|
| safety | minor | ok | concern |
| environment | ok | ok | ok |
| packaging | ok | ok | minor |
| license | ok | ok | ok |
| soundness | minor | ok | concern |
| utility | minor | ok | minor |
| **overall** | minor issues | no concerns | needs fixes |

## What each reviewer says the extension does

- **deepseek**: SlicerUPS is a CLI-first Python client for DICOMweb UPS-RS (PS3.18 §11): it creates, searches, watches, cancels and downloads results of DICOM "unified procedure step" workitems against a user-supplied DICOMweb origin, plus a small Slicer bridge that loads downloaded DICOM into the MRML scene. It targets sites that dispatch AI/analysis jobs (e.g. a gamma-analysis performer) through a PACS task queue rather than a Slicer GUI.
- **flash-lite**: SlicerUPS is a CLI-first DICOMweb UPS-RS (PS3.18) task requester and watcher for 3D Slicer and command-line workflows.
- **haiku**: SlicerUPS is a CLI-first, UI-agnostic Python client for DICOMweb UPS-RS (PS3.18 section 11). It creates, watches, cancels and downloads results for workitems on a DICOMweb server, and ships a hidden ScriptedLoadableModule bridge that loads downloaded DICOM into the Slicer scene. Its audience is users who run UPS-RS workflows against a PACS or AI origin, plus developers building on the core package.

## Disagreements (start here)

### D1. download_outputs builds the output filename from an unvalidated server-supplied UID (path traversal)
partial; category soundness; raised by deepseek, haiku; outcome after cross-examination: **real, minor (3 of 3)**
- **deepseek** (minor, medium confidence, quote verified) [`slicer_ups_client/client.py:330`](https://github.com/clicker71/SlicerUPS/blob/da2c172e6a8b3d3ad127629cc12c55f1f36cd564/slicer_ups_client/client.py#L330): download_outputs takes the SOP Instance UID straight from the origin's DICOM JSON and uses it both as a path component (`tmp / f"{instance_uid}.dcm"`) and inside the WADO-RS URL. A hostile or compromised origin could return a UID such as '../../x' and cause a .dcm file to be written outside the chosen --out directory, or inject '/', '?' or '#' into the request path. The same pattern appears in examples/gamma_pymedphys/gamma_performer.py:337-338. Impact is limited (attacker-chosen name, .dcm suffix, requires a malicious origin), so this is hardening rather than a block; note also that files with an existing name in a user-chosen --out folder are silently overwritten.
  ```
                  instance_uid = get_string(sop, REFERENCED_SOP_INSTANCE_UID)
                  if not (item_study and series_uid and instance_uid):
                      continue
                  path = tmp / f"{instance_uid}.dcm"
  ```
  Suggestion: Validate the UID against the DICOM UID character set (digits and dots) before using it, and percent-encode UIDs interpolated into request paths.
- **haiku** (major, high confidence, quote verified) [`slicer_ups_client/client.py:330`](https://github.com/clicker71/SlicerUPS/blob/da2c172e6a8b3d3ad127629cc12c55f1f36cd564/slicer_ups_client/client.py#L330): The UID comes from the Output Information Sequence in the origin's response. get_string returns it verbatim, and the only check is truthiness. A malicious or compromised origin can return a value containing path separators or '..', so write_bytes at line 341 writes outside the chosen output or temp directory, with the .dcm suffix. The write uses the user's permissions. A valid DICOM UID contains only digits and dots, so validating against that form fixes it.
  ```
  instance_uid = get_string(sop, REFERENCED_SOP_INSTANCE_UID)
                    if not (item_study and series_uid and instance_uid):
                        continue
                    path = tmp / f"{instance_uid}.dcm"
  ```
  Suggestion: Validate instance_uid (and study/series UIDs) against the DICOM UID grammar, for example ^[0-9.]+$ with a length limit, or use path.name and reject anything that changes. Add a test with a '../' UID.
- haiku on re-check: **rating minor**: slicer_ups_client/client.py:330-333 and 336: `instance_uid = get_string(sop, REFERENCED_SOP_INSTANCE_UID)` is checked only for truthiness, then used as `path = tmp / f"{instance_uid}.dcm"` and interpolated unencoded into the WADO-RS path `/instances/{instance_uid}`. `get_string` (slicer_ups_client/models.py:149-161) returns the value verbatim (`str(first)`), so a UID like `../../x` makes `tmp / ...` resolve outside the target directory (pathlib does not sanitize `..`), and `write_bytes` at line 341 then writes there with the user's permissions. The trigger needs a hostile or compromised UPS/DICOMweb origin that the user chose to connect to, the file content is also attacker-supplied, and the suffix is fixed to .dcm. Files with the same name in the out directory can be overwritten. This is a real hardening gap, and a valid DICOM UID check (digits and dots) would close it. It does not give code execution or deletion of unrelated files, so it is not blocking. Haiku's `major` is too strong for this trust model; the code path is real, so I agree it belongs in soundness, but the impact is minor. The gamma_performer example is a separate file; I did not check it in this pass.
- flash-lite on re-check: **real: yes, minor**: In slicer_ups_client/client.py lines 330-333, instance_uid is obtained from the DICOM JSON response without validation and used directly in path = tmp / f"{instance_uid}.dcm", allowing potential path traversal if a compromised or malicious origin returns a UID with path separators like ../.
- deepseek on re-check: **real: yes, minor**: Verified in slicer_ups_client/client.py:330-341: `instance_uid = get_string(sop, REFERENCED_SOP_INSTANCE_UID)` is taken verbatim from the origin's DICOM JSON (models.py:149-161 `get_string` returns `str(first)` with no validation), the only check is truthiness at line 331, and it is then used as a path component `path = tmp / f"{instance_uid}.dcm"` (line 333) and inside the WADO-RS path (line 336) before `path.write_bytes(...)` (line 341). A UID containing '../' therefore escapes the chosen --out/temp directory, and '/' '?' '#' reach the request path. Same pattern in examples/gamma_pymedphys/gamma_performer.py:337-338. Severity is minor, not major: the attacker must be the DICOMweb origin the user already configured and trusts with their images; the written name always ends in '.dcm', so only .dcm files can be created/overwritten, and no code is executed and no data leaves the machine. It is a real hardening defect (validate the UID against the digits-and-dots form) but not a concrete path to serious harm in ordinary use.

### D2. Rating of safety
rating dispute; category safety; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled: minor (minor, minor, minor)**
Ratings: deepseek minor, flash-lite ok, haiku concern
- haiku on re-check: **rating minor**: Same defect as D1 (slicer_ups_client/client.py:330-341). The unvalidated origin-supplied UID can write a .dcm file outside the chosen output folder, but this needs a malicious origin, runs no code, and does not delete user data. Under the rubric that is a real minor safety issue, not a concern or blocking. flash-lite's `ok` misses the path-escape write. Haiku's `concern` is somewhat high. Deepseek's `minor` is the closest match.
- flash-lite on re-check: **rating minor**: Soundness criterion is rated minor because unvalidated SOP Instance UIDs used in file path construction represents a robustness / hardening issue.
- deepseek on re-check: **rating minor**: Inspected slicer_ups_client/{client,dicomweb,models,watcher,catalog,parameters}.py, SlicerUPS.py, scripts/run_ups.py, CMakeLists.txt, requirements.txt, README.md and part of examples/gamma_pymedphys/gamma_performer.py. No telemetry, no eval/exec/pickle, no download-and-run of code or binaries, no listening ports, no credentials beyond an optional user-supplied Bearer token sent only to the configured root (dicomweb.py:52-60). requirements.txt only lists requests/websocket-client/PyYAML with '>=' constraints (no downgrade pins, no torch); the README's `slicer.packaging.pip_install(...)` (README.md:219) is documentation for the user to run, not executed at import. The only safety-relevant defect I found is the unvalidated server-supplied UID used as a filename (client.py:330-341), which is limited as described in D1, so safety is 'minor' rather than 'ok' or 'concern'.

### D3. Rating of soundness
rating dispute; category soundness; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled: minor (minor, minor, minor)**
Ratings: deepseek minor, flash-lite ok, haiku concern
- haiku on re-check: **rating minor**: Same defect as D1: download_outputs (slicer_ups_client/client.py:291-343) trusts the server-supplied SOP Instance UID for both the filesystem path (line 333) and the request URL (line 336), with no validation beyond truthiness (line 331). The bug is real, but it is a hardening issue for a malicious-origin case, with no data loss under ordinary use. I rate it minor. flash-lite's `ok` is slightly lenient given the unvalidated path; haiku's `concern` overstates it.
- flash-lite on re-check: **rating minor**: Soundness criterion is rated minor due to the unvalidated instance_uid path construction in client.py.
- deepseek on re-check: **rating minor**: The code largely does what it claims (ScriptedLoadableModule in SlicerUPS.py:23-39, heavy imports deferred in dicomweb.py:42 and :113, no Qt/Slicer imports in the core), but there are several real minor defects: the path-traversal filename in client.py:330-341; instances are silently skipped when the item omits a series UID (client.py:331-332 `if not (item_study and series_uid and instance_uid): continue`) so a partial download is reported as success; watcher.py:82-95 `recv()` blocks without a timeout so the `--timeout` deadline in `_watch_ws` (watcher.py:202-217) is only checked between frames; and `Subscription.close()` (watcher.py:97-112) unconditionally DELETEs the subscription although the module docstring (watcher.py:16-17) promises 'never DELETE a subscription another watcher still uses'. None of these break loading or cause harm in ordinary use, so soundness is 'minor', not 'ok' and not 'concern'.


## Findings from some reviewers

### --timeout is not honoured while a WebSocket channel is open
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`slicer_ups_client/watcher.py:82`](https://github.com/clicker71/SlicerUPS/blob/da2c172e6a8b3d3ad127629cc12c55f1f36cd564/slicer_ups_client/watcher.py#L82): Subscription.recv ignores its timeout argument and calls the blocking ws.recv(); _watch_ws only checks the deadline between frames (watcher.py:203-205). With the default --watch-mode auto against an origin that does open a channel but never sends a terminal event, `run --timeout 60` blocks indefinitely instead of raising TimeoutError.
  ```
      def recv(self, timeout: Optional[float] = None) -> WorkitemEvent | None:
          while True:
              frame = self._ws.recv()
  ```
  Suggestion: Pass the remaining time to the socket (websocket-client supports a timeout on recv) or use a settimeout on the connection, and re-check the deadline.

### Catalog entry tracks the moving branch `main` instead of a pinned commit
minor; packaging; raised by haiku
- **haiku** (minor, high confidence, quote verified) [`CMakeLists.txt:11`](https://github.com/clicker71/SlicerUPS/blob/da2c172e6a8b3d3ad127629cc12c55f1f36cd564/CMakeLists.txt#L11): The catalog entry sets scm_revision to "main", so a future commit is built without review. Policy allows branch references, but this review covers only da2c172. Pinning the reviewed commit would make the approval match the code that was reviewed.
  ```
  set(EXTENSION_HOMEPAGE "https://github.com/clicker71/SlicerUPS")
  ```
  Suggestion: Set scm_revision to da2c172e6a8b3d3ad127629cc12c55f1f36cd564, or document that future updates need re-review.

### Extension is hidden with no GUI, no Slicer-side test and no clinical-use disclaimer
minor; utility; raised by deepseek, haiku
- **deepseek** (minor, high confidence, quote verified) [`SlicerUPS.py:37`](https://github.com/clicker71/SlicerUPS/blob/da2c172e6a8b3d3ad127629cc12c55f1f36cd564/SlicerUPS.py#L37): A user who installs the extension sees nothing in the module list; the only Slicer-facing function, import_outputs (SlicerUPS.py:42), is called by nothing in the repository, and the hooks are examples. For a tool that can queue and cancel clinical imaging tasks and download result objects, README.md also carries no research/clinical-use disclaimer and no statement about validating results before clinical use.
  ```
          # CLI-only for now: keep out of the GUI module list. Flip to False and
          # add a Widget when a GUI lands.
          self.parent.hidden = True
  ```
  Suggestion: Add a short 'Status: alpha, not for clinical use' note to README.md and, when a widget lands, unhide the module; consider a Slicer-side smoke test for import_outputs.
- **haiku** (minor, medium confidence, quote verified) [`SlicerUPS.py:39`](https://github.com/clicker71/SlicerUPS/blob/da2c172e6a8b3d3ad127629cc12c55f1f36cd564/SlicerUPS.py#L39): The Slicer bridge registers a hidden module whose only code path (import_outputs) has no caller in this extension. Users who install the extension see nothing to use from the GUI. The README and module help text present it as a Slicer tool.
  ```
  self.parent.hidden = True
  ```
  Suggestion: Clarify in the catalog description and README that the Slicer part is a CLI/Python library for now, or add a small widget or tests that exercise import_outputs.

### NUMERIC parameter decoding can abort the whole workitem decode on malformed server data
minor; soundness; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`slicer_ups_client/parameters.py:112`](https://github.com/clicker71/SlicerUPS/blob/da2c172e6a8b3d3ad127629cc12c55f1f36cd564/slicer_ups_client/parameters.py#L112): float(raw) raises ValueError for a non-numeric DS value returned by the origin; decode_parameters has no guard, so _to_workitem fails and the caller cannot even read the workitem state. The CLI then reports a traceback rather than a usable error.
  ```
      elif value_type == "NUMERIC":
          raw = get_string(item, NUMERIC_VALUE)
          value = float(raw) if raw is not None else None
  ```
  Suggestion: Wrap the conversion and fall back to None (or the raw string) with a logged warning.

### Subscriptions are never closed, so the WebSocket and the server-side subscription leak
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`slicer_ups_client/watcher.py:169`](https://github.com/clicker71/SlicerUPS/blob/da2c172e6a8b3d3ad127629cc12c55f1f36cd564/slicer_ups_client/watcher.py#L169): Subscription.close() (which closes the socket and DELETEs /workitems/{uid}/subscribers/{ae}) is never called by watch()/_watch_ws(), and the entry stays in Watcher._shared forever. A long-running process (the CLI loop, or a future GUI) accumulates open sockets and leaves subscriptions registered on the origin for every workitem it ever watched.
  ```
          sub = Subscription(self._client, workitem_uid, ae_title, ws)
          with self._lock:
              self._shared[key] = sub
          return sub
  ```
  Suggestion: Close the subscription in a finally block in _watch_ws (or when a terminal state is reached) and drop it from _shared.

### watch mode 'auto' does not fall back to polling when the Subscribe POST returns an HTTP error
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`slicer_ups_client/watcher.py:193`](https://github.com/clicker71/SlicerUPS/blob/da2c172e6a8b3d3ad127629cc12c55f1f36cd564/slicer_ups_client/watcher.py#L193): subscribe() calls self._client.post(...), which raises DicomwebError (a plain Exception, dicomweb.py:20) on any non-2xx. watch() only catches RuntimeError, so an origin that refuses the subscription POST with 4xx/5xx makes `run --watch-mode auto` and `watch --watch-mode auto` abort instead of polling - contradicting the docstring at watcher.py:129-131 and the README claim that the client 'transparently falls back to polling'. The workitem has already been created at that point, so the user is left with a queued task and a traceback.
  ```
              except RuntimeError:
                  if mode == "websocket":
                      raise
  ```
  Suggestion: Catch DicomwebError (or Exception) around subscribe() in auto mode and fall through to _watch_poll, keeping the hard failure only for mode='websocket'.

### Context-menu hook example is a non-functional placeholder
info; soundness; raised by deepseek
- **deepseek** (info, high confidence, quote verified) [`hooks/context_menu_example.py:21`](https://github.com/clicker71/SlicerUPS/blob/da2c172e6a8b3d3ad127629cc12c55f1f36cd564/hooks/context_menu_example.py#L21): The example advertised in hooks/README.md as 'a Subject Hierarchy context-menu item that runs a workitem for the selected study' never runs anything (the call is behind `if False`) and would pass code=None if it did. A user copying it gets a no-op. It is clearly labelled as an example, so this is informational.
  ```
      uid = client.run(study_uid, code=None) if False else None  # placeholder
      log.info("started workitem %s", uid)
  ```
  Suggestion: Either implement the call with a real Code or mark the file as a skeleton in its first line.

### README tells users to pip_install packages Slicer already bundles, via an API name I could not confirm
info; environment; raised by deepseek, haiku
- **deepseek** (info, low confidence, quote verified) [`README.md:213`](https://github.com/clicker71/SlicerUPS/blob/da2c172e6a8b3d3ad127629cc12c55f1f36cd564/README.md#L213): This is documentation, not code, and nothing installs at import. Two points: `requests` is bundled with Slicer, so a pip install into Slicer's environment can upgrade/replace the bundled copy that other extensions rely on; and the documented Slicer API is `slicer.util.pip_install` - I could not verify that `slicer.packaging.pip_install` exists in the targeted Slicer version.
  ```
  3D Slicer's embedded Python does **not** read `requirements.txt`
  automatically. On the CLI use your own venv
  (`pip install -r requirements.txt`); inside Slicer install the dependencies
  per-node:
  
  '''python
  ```
  Suggestion: Recommend installing only the optional packages (websocket-client, PyYAML) and use the documented slicer.util.pip_install, or state that requests is already bundled.
- **haiku** (info, low confidence, quote verified) [`README.md:219`](https://github.com/clicker71/SlicerUPS/blob/da2c172e6a8b3d3ad127629cc12c55f1f36cd564/README.md#L219): This is a manual user step, not automatic installation. The package list includes PyYAML and websocket-client, which Slicer may not bundle. Installing them with pip could change versions of shared packages that Slicer relies on. The README does not mention possible version conflicts.
  ```
  slicer.packaging.pip_install("requests PyYAML websocket-client")
  ```
  Suggestion: Say which packages Slicer already bundles, and pin the optional packages with minimum versions rather than leaving them open-ended.

### RESOURCES lists directories; verify the installed package contains the core module
info; packaging; raised by deepseek
- **deepseek** (info, low confidence, quote verified) [`CMakeLists.txt:28`](https://github.com/clicker71/SlicerUPS/blob/da2c172e6a8b3d3ad127629cc12c55f1f36cd564/CMakeLists.txt#L28): slicerMacroBuildScriptedModule's RESOURCES handling is normally file-oriented; if it uses install(FILES ...), passing directories would either fail the install or omit the core package, in which case the documented `from slicer_ups_client import ...` usage inside Slicer would not work from the installed extension. SlicerUPS.py itself does not import the package, so the module would still load - the failure would be silent. I could not verify the macro's behaviour here.
  ```
    RESOURCES slicer_ups_client scripts hooks
  ```
  Suggestion: Confirm from a built package that lib/Slicer-*/qt-scripted-modules/ contains slicer_ups_client/, scripts/ and hooks/, or list the files explicitly.

### Unit tests are not installed or run by the extension build
info; packaging; raised by deepseek, haiku
- **deepseek** (info, high confidence, quote verified) [`CMakeLists.txt:25`](https://github.com/clicker71/SlicerUPS/blob/da2c172e6a8b3d3ad127629cc12c55f1f36cd564/CMakeLists.txt#L25): tests/ is not in RESOURCES and WITH_GENERIC_TESTS only adds the generic 'module loads' test, so the 40+ pytest cases in tests/ never run in the extension build or in the Slicer test suite. The tests also need pytest, which is not declared anywhere.
  ```
  slicerMacroBuildScriptedModule(
    NAME ${MODULE_NAME}
    SCRIPTS SlicerUPS.py
    RESOURCES slicer_ups_client scripts hooks
    WITH_GENERIC_TESTS
  )
  ```
  Suggestion: Add a CTest that runs the pytest suite (or document how to run it) so regressions are caught by the extension build.
- **haiku** (info, high confidence, quote verified) [`CMakeLists.txt:17`](https://github.com/clicker71/SlicerUPS/blob/da2c172e6a8b3d3ad127629cc12c55f1f36cd564/CMakeLists.txt#L17): The automated text scan hint is confirmed: CMakeLists.txt sets no icon URL, although SlicerUPS.png exists at the repository root. This is cosmetic and non-blocking.
  ```
  set(EXTENSION_DEPENDS "NA")
  ```
  Suggestion: Set EXTENSION_ICONURL to the raw URL of SlicerUPS.png.

### search verb ignores --body-part
info; soundness; raised by deepseek
- **deepseek** (info, high confidence, quote verified) [`scripts/run_ups.py:93`](https://github.com/clicker71/SlicerUPS/blob/da2c172e6a8b3d3ad127629cc12c55f1f36cd564/scripts/run_ups.py#L93): The search subparser defines --body-part (run_ups.py:45) but the filter dict only ever contains Modality, so the documented '--modality / --body-part filters' (README.md:42-44) silently drops the body part.
  ```
      if args.verb == "search":
          for item in client.search({"Modality": args.modality} if args.modality else {}):
  ```
  Suggestion: Add the body-part key to the filter dict, or remove the option.


## Reviewer summaries

### DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`): minor issues
Well-structured, honest code: pure-Python core with no Qt/Slicer imports, all heavy imports (requests, websocket-client, PyYAML) deferred, no import-time side effects, no pip installs in code, no telemetry, no eval/pickle, yaml.safe_load only, and network traffic goes only to the root URL the user passes. MIT license present; no third-party binaries or model weights committed. Weaknesses are ordinary bugs and usability: the "auto" watch mode does not fall back to polling when the Subscribe POST returns an HTTP error, --timeout is ineffective on the WebSocket path, subscriptions are never closed, and the module is hidden with no GUI and no Slicer-side test. Nothing malicious or concealed; the .coderabbit.yaml is ordinary AI-reviewer config with no instructions to approve or skip checks.
Not checked: The full Extensions Index catalog entry: only scm_url and scm_revision were provided, so $schema, category, description, icon URL and build_dependencies could not be verified (the automated hint about a missing EXTENSION_ICONURL could not be confirmed or refuted).; Whether the referenced commit da2c172e6a8b3d3ad127629cc12c55f1f36cd564 exists and matches the files shown - no git or network access.; Whether slicerMacroBuildScriptedModule installs directory-valued RESOURCES entries, and therefore whether the installed extension actually contains slicer_ups_client/.; Whether `slicer.packaging.pip_install` exists in the targeted Slicer version, and whether websocket-client is bundled with Slicer as dicomweb.py:8-9 claims.; Contents of the binary files SlicerUPS.png and demo.png (only sizes inspected).; Whether the extension builds or its tests pass in CI - no build or test execution was possible.; Runtime behaviour against a real UPS-RS origin (dcm4chee-arc, Clarus) was not exercised.
Questions for the author: Does a built package contain slicer_ups_client/, scripts/ and hooks/ under the module directory, so that `from slicer_ups_client import ...` works inside Slicer?; Should `--watch-mode auto` fall back to polling when the Subscribe POST itself returns an HTTP error (currently DicomwebError escapes watch())?; Should --timeout apply to the WebSocket path, where ws.recv() currently blocks indefinitely?; Is `slicer.packaging.pip_install` the intended API, or should the README use `slicer.util.pip_install` and avoid reinstalling the bundled `requests`?; Would you add a short 'alpha / not for clinical use' disclaimer to README.md?

### Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`): no concerns
SlicerUPS is a well-structured, CLI-first DICOMweb UPS-RS task requester and watcher extension for 3D Slicer. The codebase maintains a clean separation between the UI-agnostic client core (`slicer_ups_client`) and the Slicer MRML bridge (`SlicerUPS.py`). Packaging, licensing (MIT), safety, and environment handling are fully compliant with Slicer standards. Comprehensive unit tests and examples are included. 🟢 Recommend merge.
Not checked: Execution of full test suite against a live DICOMweb server (unit tests cover core logic and client mocking)

### Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`): needs fixes
I found no malicious or concealed behaviour, no network activity at Slicer startup, and no package installation at import. The Slicer module is hidden and CLI-first, and the core is well separated from Slicer. The main defect is in download_outputs: the filename is built from a server-supplied SOP Instance UID without validation, which allows writes outside the output folder. The catalog entry also tracks `main` rather than a pinned commit, and the README's dependency-install guidance is manual. Overall this needs a fix to the path handling before I would call it clean.
Not checked: The remote source at scm_url was not fetched. I reviewed only the files supplied in the prompt and did not confirm that commit da2c172 exists or that it matches them.; tests/ (test_catalog.py, test_client.py, test_parameters.py) were not read. Their content is unknown, though their names show the core is covered.; examples/gamma_pymedphys/README.md and the other example scripts were read only as supplied, and their pymedphys behaviour was not verified.; The Slicer runtime behaviour of slicerMacroBuildScriptedModule, the generic tests, and the bundled status of websocket-client and PyYAML in Slicer were not verified.; The clarus-pacs server side and any real DICOMweb endpoint were not tested. Nothing was run.
Questions for the author: Will the download_outputs path be validated against the DICOM UID grammar before it is used as a filename?; Is the Slicer module intended to stay hidden, or will a widget that calls import_outputs be added?; Will the catalog entry be pinned to a reviewed commit rather than `main`?

