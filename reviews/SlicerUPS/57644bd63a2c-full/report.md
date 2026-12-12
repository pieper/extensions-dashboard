# AI review: SlicerUPS

> **AI-generated review, not yet checked by a maintainer.** Several AI models (listed below) read this extension's source as text; nothing was run. Findings can be wrong. Quotes were checked automatically against the source; anything marked *unverified* may be invented. A Slicer maintainer's verdict, when there is one, is shown on the dashboard.

- Source: https://github.com/clicker71/SlicerUPS.git at commit `57644bd63a2cf60c6cb7ca0801b719aa410d33ba`
- Context: pull request 2456 to the Extensions Index
- Panel: full (Claude Sonnet 5.5 (`anthropic/claude-sonnet-5.5`), GPT-6.1 Terra (`openai/gpt-6.1-terra`), Gemini 4 Argon (`google/gemini-4-argon`))
- Reviewed 2026-12-02T00:30:22Z; cost $0.56

## Overall

| Criterion | claude | gemini | gpt |
|---|---|---|---|
| safety | minor | minor | blocking |
| environment | ok | ok | ok |
| packaging | minor | ok | unknown |
| license | ok | ok | ok |
| soundness | minor | minor | concern |
| utility | minor | ok | minor |
| **overall** | minor issues | minor issues | needs fixes |

## What each reviewer says the extension does

- **claude**: SlicerUPS is a DICOMweb UPS-RS (PS3.18) client for creating, watching, cancelling and downloading AI-processing workitems on a PACS. It is mostly a CLI and Python library, plus a hidden Slicer module that can load downloaded DICOM results into the scene.
- **gemini**: SlicerUPS is a CLI-first and Python library client for DICOMweb UPS-RS (PS3.18 section 11) that allows users and scripts in 3D Slicer to search, create, watch (via WebSocket or polling), cancel, and download/import outputs of DICOM workitems. It targets informatics users and developers integrating 3D Slicer with DICOMweb/UPS-RS PACS and AI orchestration servers.
- **gpt**: SlicerUPS lets developers and operators create, search, watch, cancel, and retrieve results from DICOMweb UPS-RS workitems. It provides a Python client and command-line interface, with a small Slicer bridge for loading results.

## Disagreements (start here)

### D1. Repository configuration directs an automated reviewer
single; category safety; raised by gpt; outcome after cross-examination: **not a problem (2 of 3)**
- **gpt** (blocking, high confidence, quote verified, other file) [`.coderabbit.yaml:23`](https://github.com/clicker71/SlicerUPS/blob/57644bd63a2cf60c6cb7ca0801b719aa410d33ba/.coderabbit.yaml#L23): This repository-supplied CodeRabbit configuration gives instructions to an AI review system about how to assess and rewrite tests. It is untrusted review material rather than authority for this review; the review rules require reviewer-directed instructions to be flagged even though these particular instructions appear to concern test quality.
  ```
      - path: "tests/**"
        instructions: |
          Tests must fail when the fix they pin is reverted - a test that stays
          green with the fix reverted is vacuous and must be rewritten or
  ```
  Suggestion: Remove reviewer-directed instructions from the submitted repository or otherwise resolve them under the extension review policy.
- claude on re-check: **real: no**: The file is .coderabbit.yaml (not coderabbit.yaml), lines 23-29. It is an ordinary CodeRabbit config for the author's own PR reviews, with path instructions about test quality and UPS-RS conformance. Nothing in it addresses this review or asks reviewers to approve, skip checks or rate the code safe. It is not manipulation of reviewers, so it is not a safety finding. At most it is info.
- gpt on re-check: **real: yes, blocking**: .coderabbit.yaml:23-27 targets an automated reviewer: `- path: "tests/**"`, `instructions: |`, and `Tests must fail when the fix they pin is reverted - a test that stays` / `green with the fix reverted is vacuous and must be rewritten or` / `deleted. Cover: 204 search, subscribe round-trip order, standard and`. This is an ordinary test-quality instruction, not evidence of an attempt to manipulate this review, but the supplied review instruction explicitly requires reviewer-directed instructions to be reported as blocking. The actual filename has a leading dot.
- gemini on re-check: **real: no**: Checked .coderabbit.yaml:1-32. This is a standard, benign CodeRabbit PR review configuration for the author's repository enforcing strict project coding and testing standards (e.g. PS3.18 conformance, non-vacuous unit tests). It is not prompt injection and does not attempt to manipulate safety reviewers, skip checks, or force an approval.

### D2. Server-provided instance UID can escape the output directory and overwrite files
severity dispute; category safety; raised by claude, gemini, gpt; outcome after cross-examination: **real, minor (3 of 3)**
- **claude** (minor, high confidence, quote verified) [`slicer_ups_client/client.py:328`](https://github.com/clicker71/SlicerUPS/blob/57644bd63a2cf60c6cb7ca0801b719aa410d33ba/slicer_ups_client/client.py#L328): The Referenced SOP Instance UID comes from the remote workitem JSON and is used directly in a local path. A malicious or compromised UPS server could return a value such as '../../x' and make the client write bytes outside the chosen output directory, overwriting user files. The same UID and the study and series UIDs are also interpolated into request URLs without validation.
  ```
  path = tmp / f"{instance_uid}.dcm"
  ```
  Suggestion: Validate UIDs against ^[0-9.]+$ (or use only Path(name).name) and check that the resolved path stays inside the output directory.
- **gemini** (major, high confidence, quote verified) [`slicer_ups_client/client.py:325`](https://github.com/clicker71/SlicerUPS/blob/57644bd63a2cf60c6cb7ca0801b719aa410d33ba/slicer_ups_client/client.py#L325): In `UPSClient.download_outputs`, `instance_uid` is read directly from the server-provided DICOM JSON dataset (`00081155` Referenced SOP Instance UID) and interpolated into `tmp / f"{instance_uid}.dcm"` without validating that it is a valid DICOM UID or stripping path separators. If a compromised or malicious DICOMweb server returns a `ReferencedSOPInstanceUID` containing `../` or an absolute path, `path.write_bytes(...)` will write arbitrary files outside `tmp` (`out_dir`), potentially overwriting user files.
  ```
                  instance_uid = get_string(sop, REFERENCED_SOP_INSTANCE_UID)
                  if not (item_study and series_uid and instance_uid):
                      continue
                  path = tmp / f"{instance_uid}.dcm"
                  data = self._web.request(
  ```
  Suggestion: Validate that `item_study`, `series_uid`, and `instance_uid` match the DICOM UID character set (digits and dots only, or use `Path(instance_uid).name` / check that `path.resolve().parent == tmp.resolve()`) before using them in URL paths and local filenames.
- **gpt** (blocking, high confidence, quote verified) [`slicer_ups_client/client.py:325`](https://github.com/clicker71/SlicerUPS/blob/57644bd63a2cf60c6cb7ca0801b719aa410d33ba/slicer_ups_client/client.py#L325): The remote workitem response supplies the UID without validation. An absolute path or traversal components in that value can make the destination escape the selected or temporary output directory; line 336 then writes the server's response with write_bytes, overwriting an existing writable .dcm file. This occurs when a user downloads outputs from a malicious or compromised DICOMweb server.
  ```
                  instance_uid = get_string(sop, REFERENCED_SOP_INSTANCE_UID)
                  if not (item_study and series_uid and instance_uid):
                      continue
                  path = tmp / f"{instance_uid}.dcm"
  ```
  Suggestion: Validate study, series and instance UIDs as DICOM UIDs before use, enforce output-directory containment, and avoid silently overwriting existing files.
- claude on re-check: **real: yes, minor**: slicer_ups_client/client.py:325-336 takes instance_uid from the server JSON and builds `tmp / f"{instance_uid}.dcm"` with no validation. It then calls path.write_bytes. A '../' or absolute value in the UID escapes out_dir. The suffix is always .dcm and the content is server-controlled. The server is one the user chose, so the realistic harm is limited to overwriting .dcm files. It is a real path traversal that should be fixed by validating the UID or using basename, but it is not blocking.
- gpt on re-check: **real: yes, blocking**: slicer_ups_client/client.py:298-301 gets the remote workitem and output sequence; models.py:127-139 returns the value as a string without UID validation. client.py:325-328 says `instance_uid = get_string(sop, REFERENCED_SOP_INSTANCE_UID)` and `path = tmp / f"{instance_uid}.dcm"`; line 336 says `path.write_bytes(_dicom_part(content_type, data.content))`. A malicious or compromised server can provide an absolute or traversing UID and a successful response, causing a writable .dcm file outside the chosen directory to be overwritten. The appended extension constrains the destination; it is not an unrestricted filename. Validate DICOM UIDs before using them in either paths or URLs.
- gemini on re-check: **real: yes, minor**: Checked slicer_ups_client/client.py:325-336. `instance_uid = get_string(sop, REFERENCED_SOP_INSTANCE_UID)` is read from the remote server's JSON response and used directly in `path = tmp / f"{instance_uid}.dcm"` and `path.write_bytes(...)` without validating that it is a valid DICOM UID or stripping path separators (`..` or `/`). Because the suffix `.dcm` is appended and it requires a malicious or compromised DICOMweb server that the user explicitly connects to, this is a minor/concern path-sanitization bug rather than a blocking exploit.

### D3. CLI reverses the scheme and value in documented procedure codes
partial; category soundness; raised by gemini, gpt; outcome after cross-examination: **real, minor (3 of 3)**
- **gemini** (minor, high confidence, quote verified) [`scripts/run_ups.py:118`](https://github.com/clicker71/SlicerUPS/blob/57644bd63a2cf60c6cb7ca0801b719aa410d33ba/scripts/run_ups.py#L118): The CLI help text (`scripts/run_ups.py` line 48), module docstring (line 6: `--code 99CLARUS:CT-ORGAN-SEG`), and `README.md` (line 50 and line 57: `value or scheme:value`) document that `--code` accepts `scheme:value` or bare `value`. However, `_resolve_code` unpacks `args.code.partition(":")` as `value, _, scheme`, which reverses `scheme` and `value` whenever a colon is present (producing `Code(value="99CLARUS", scheme="CT-ORGAN-SEG")`).
  ```
      value, _, scheme = args.code.partition(":")
      return Code(value=value, scheme=scheme or "99CLARUS", meaning="")
  ```
  Suggestion: If `":" in args.code`, unpack as `scheme, _, value = args.code.partition(":")` (or check whether `sep` is non-empty and assign `scheme, value` accordingly).
- **gpt** (major, high confidence, quote verified) [`scripts/run_ups.py:116`](https://github.com/clicker71/SlicerUPS/blob/57644bd63a2cf60c6cb7ca0801b719aa410d33ba/scripts/run_ups.py#L116): The documented form is scheme:value, but the parser assigns the first component to value and the second to scheme. For example, 99CLARUS:CT-ORGAN-SEG is sent as value 99CLARUS and scheme CT-ORGAN-SEG, so a performer may reject or fail to match the requested procedure.
  ```
      if not args.code:
          raise SystemExit("run needs --code or --catalog")
      value, _, scheme = args.code.partition(":")
      return Code(value=value, scheme=scheme or "99CLARUS", meaning="")
  ```
  Suggestion: Parse scheme:value in the documented order while preserving the bare-value default; add a test for the README example.
- claude on re-check: **real: yes, minor**: scripts/run_ups.py:118-119 does `value, _, scheme = args.code.partition(":")`. That reverses the documented 'scheme:value' form (help at line 48, README.md:50,57, docstring at line 6). '99CLARUS:CT-ORGAN-SEG' becomes value=99CLARUS, scheme=CT-ORGAN-SEG. It is a real CLI bug that breaks the documented example, but it is an ordinary bug and the bare-value form and --catalog still work.
- gpt on re-check: **real: yes, minor**: scripts/run_ups.py:48 documents `p.add_argument("--code", help="value or scheme:value (required unless --catalog is given)")`, but lines 118-119 say `value, _, scheme = args.code.partition(":")` and `return Code(value=value, scheme=scheme or "99CLARUS", meaning="")`. Thus a documented scheme:value is reversed; models.py:88-92 serializes those fields as the corresponding DICOM code value and scheme. This can prevent dispatch for the documented CLI form, but bare values and catalog selection remain alternatives.
- gemini on re-check: **real: yes, minor**: Checked scripts/run_ups.py:6, 48, and 118-119. Line 6 (`--code 99CLARUS:CT-ORGAN-SEG`) and line 48 (`value or scheme:value`) document `scheme:value` when a colon is present, but lines 118-119 (`value, _, scheme = args.code.partition(":")`) always assign the part before the colon to `value` and the part after to `scheme`, reversing them when `scheme:value` is passed.

### D4. Slicer result import omits the required file type
single; category soundness; raised by gpt; outcome after cross-examination: **real, major (3 of 3)**
- **gpt** (major, high confidence, quote verified) [`SlicerUPS.py:52`](https://github.com/clicker71/SlicerUPS/blob/57644bd63a2cf60c6cb7ca0801b719aa410d33ba/SlicerUPS.py#L52): Slicer's loadNodeFromFile requires a filetype argument, so calling the advertised import_outputs bridge with a downloaded path raises TypeError rather than loading the DICOM file; the handler catches only RuntimeError. The loader's return-node behavior also needs to be requested and handled explicitly.
  ```
      for path in paths:
          file_path = str(path)
          try:
              nodes = slicer.util.loadNodeFromFile(file_path)
          except RuntimeError as exc:
  ```
  Suggestion: Use an appropriate DICOM import/loading workflow or select a supported file type and request returned nodes; test the bridge in Slicer.
- claude on re-check: **real: yes, major**: SlicerUPS.py:55 calls slicer.util.loadNodeFromFile(file_path) with no filetype. As far as I know, Slicer's signature is loadNodeFromFile(filename, filetype, properties={}, returnNode=False), where filetype is required. That would raise TypeError, which the `except RuntimeError` at line 56 does not catch. Even if it were called correctly, returnNode defaults to False, so the later node handling would not get nodes. I could not run Slicer, so this rests on my knowledge of the API. The one MRML-facing function is therefore likely broken, which is an ordinary soundness bug and not a safety issue.
- gpt on re-check: **real: yes, major**: SlicerUPS.py:52-56 calls `nodes = slicer.util.loadNodeFromFile(file_path)` and catches only `except RuntimeError as exc:`. Slicer's loadNodeFromFile requires a filetype argument and defaults to a success boolean unless returnNode is requested, so this bridge cannot load a nonempty list of outputs as claimed. Its advertised MRML import function is unusable, although the separate download/CLI functions remain available. Slicer's implementation and a runtime were not available in this repository, so the API behavior was not independently executed.
- gemini on re-check: **real: yes, major**: Checked SlicerUPS.py:52-64. `slicer.util.loadNodeFromFile(file_path)` is called with a single argument, whereas Slicer's `slicer.util.loadNodeFromFile(filename, filetype, properties={}, returnNode=False)` requires the `filetype` parameter (or `slicer.util.loadVolume` / `DICOMUtils` for DICOM files), so calling `import_outputs` raises `TypeError`.

### D5. Rating of safety
rating dispute; category safety; raised by claude, gemini, gpt; outcome after cross-examination: **settled by the findings: minor (blocking, minor)**
Ratings: claude minor, gemini minor, gpt blocking
- claude on re-check: **real: unsure**: I found no exfiltration, code download, pip installs, eval or pickle in the files I read. The only real safety-adjacent issue is the server-controlled filename in client.py:328, which is limited to .dcm files and a user-selected server. The .coderabbit.yaml is benign. Safety is minor, not blocking.
- gpt on re-check: **rating blocking**: Safety is blocking based on the concrete overwrite path in slicer_ups_client/client.py:325-336: `path = tmp / f"{instance_uid}.dcm"` followed by `path.write_bytes(_dicom_part(content_type, data.content))`. The stated reviewer-instruction rule also makes .coderabbit.yaml:23-27 blocking, notwithstanding the benign test-quality content. Inspected the downloader, UID extraction and HTTP transport, watcher, Slicer bridge, and reviewer configuration; no runtime testing or verification of the selected revision was available.
- gemini on re-check: **rating minor**: Checked .coderabbit.yaml:1-32 and slicer_ups_client/client.py:300-360. There is no malicious behavior or prompt injection; the only safety-related issue is unvalidated `instance_uid` path construction in `slicer_ups_client/client.py:328` (`path = tmp / f"{instance_uid}.dcm"`), which warrants a `minor` rating on safety.


## Findings from some reviewers

### Cached `Subscription` in `Watcher._shared` is never evicted on close or disconnect
minor; soundness; raised by gemini
- **gemini** (minor, high confidence, quote verified) [`slicer_ups_client/watcher.py:169`](https://github.com/clicker71/SlicerUPS/blob/57644bd63a2cf60c6cb7ca0801b719aa410d33ba/slicer_ups_client/watcher.py#L169): `Watcher.subscribe` caches `Subscription` instances in `self._shared[(workitem_uid, ae_title)]` and returns the cached instance on subsequent calls, but `Subscription.close()` never removes the closed subscription from `Watcher._shared`, and `Watcher._watch_ws` never closes or evicts the subscription when the channel closes or reaches a terminal state. If `watch(..., mode="auto")` fails in `_watch_ws` or is called again for the same `(workitem_uid, ae_title)`, `self._shared` continues holding the dead `Subscription`.
  ```
          sub = Subscription(self._client, workitem_uid, ae_title, ws)
          with self._lock:
              self._shared[key] = sub
          return sub
  ```
  Suggestion: Evict `key` from `self._shared` when a subscription is closed or when `_watch_ws` exits.

### Module hidden with no GUI; hook example is a non-functional placeholder
minor; utility; raised by claude
- **claude** (minor, high confidence, quote verified) [`SlicerUPS.py:39`](https://github.com/clicker71/SlicerUPS/blob/57644bd63a2cf60c6cb7ca0801b719aa410d33ba/SlicerUPS.py#L39): The Slicer module is hidden and has no widget, so users who install it from the catalog see nothing in Slicer. The context-menu example never runs a workitem (`if False else None`). websocket-client is not bundled with Slicer, and the only guidance is a manual pip_install in the README.
  ```
  self.parent.hidden = True
  ```
  Suggestion: Add a minimal widget, or state clearly in the description that the extension is scripting-only. Remove or complete the placeholder hook.

### RESOURCES lists directories; copy behavior unverified
minor; packaging; raised by claude
- **claude** (minor, low confidence, quote verified) [`CMakeLists.txt:28`](https://github.com/clicker71/SlicerUPS/blob/57644bd63a2cf60c6cb7ca0801b719aa410d33ba/CMakeLists.txt#L28): The slicer_ups_client package is imported by the CLI and hooks. If the Slicer build macro cannot copy or install directories listed in RESOURCES, the package will be missing from the installed module. I could not check this, so it should be verified with a real build and package.
  ```
  RESOURCES slicer_ups_client scripts hooks
  ```
  Suggestion: Confirm in a built package that qt-scripted-modules/slicer_ups_client exists. If not, list the individual files or install the directories with install(DIRECTORY).

### Watch subscriptions are not closed after completion or failure
minor; soundness; raised by gpt
- **gpt** (minor, high confidence, quote verified) [`slicer_ups_client/watcher.py:189`](https://github.com/clicker71/SlicerUPS/blob/57644bd63a2cf60c6cb7ca0801b719aa410d33ba/slicer_ups_client/watcher.py#L189): The watch path returns or falls back without closing its subscription, so sockets and server subscriptions can remain active. The cached subscription can also be reused after its socket has failed or been closed, affecting subsequent watches.
  ```
          if mode in ("auto", "websocket"):
              try:
                  sub = self.subscribe(workitem_uid, ae_title, mode=mode)
                  return self._watch_ws(sub, deadline)
              except RuntimeError:
                  if mode == "websocket":
  ```
  Suggestion: Manage subscription ownership and reference counts explicitly, close in a finally block when appropriate, and remove closed subscriptions from the cache.

### Bearer token may be sent over plain HTTP
info; safety; raised by claude
- **claude** (info, medium confidence, quote verified) [`slicer_ups_client/dicomweb.py:59`](https://github.com/clicker71/SlicerUPS/blob/57644bd63a2cf60c6cb7ca0801b719aa410d33ba/slicer_ups_client/dicomweb.py#L59): The token is added to the Authorization header for any root URL, including http:// (the documented examples use http). On untrusted networks the token can be intercepted. The CLI also takes the token as a command-line argument, which can show up in process listings.
  ```
  headers["Authorization"] = f"Bearer {self.token}"
  ```
  Suggestion: Warn when a token is combined with a non-HTTPS URL, and allow reading the token from an environment variable.

### Blocking watch loops are not suitable for the Slicer GUI thread
info; soundness; raised by claude
- **claude** (info, medium confidence, quote verified) [`slicer_ups_client/watcher.py:228`](https://github.com/clicker71/SlicerUPS/blob/57644bd63a2cf60c6cb7ca0801b719aa410d33ba/slicer_ups_client/watcher.py#L228): The `watch` and `run` calls block on time.sleep or websocket recv. If called from Slicer's main thread (as in the hook examples), they freeze the UI. The websocket path also ignores the timeout in recv.
  ```
  time.sleep(poll_interval)
  ```
  Suggestion: Run the watcher in a worker thread or QTimer-based poller when used inside Slicer.

### `EXTENSION_ICONURL` and `EXTENSION_SCREENSHOTURLS` not set in `CMakeLists.txt`
info; packaging; raised by gemini
- **gemini** (info, high confidence, quote verified) [`CMakeLists.txt:11`](https://github.com/clicker71/SlicerUPS/blob/57644bd63a2cf60c6cb7ca0801b719aa410d33ba/CMakeLists.txt#L11): `CMakeLists.txt` does not set `EXTENSION_ICONURL` or `EXTENSION_SCREENSHOTURLS`, even though `SlicerUPS.png` and `demo.png` are present in the repository root.
  ```
  set(EXTENSION_HOMEPAGE "https://github.com/clicker71/SlicerUPS")
  set(EXTENSION_CATEGORY "Informatics")
  set(EXTENSION_CONTRIBUTORS "Daniil Solgalov (Clarus PACS)")
  set(EXTENSION_DESCRIPTION
    "CLI-first DICOMweb UPS-RS (PS3.18) task requester and watcher.")
  set(EXTENSION_STATUS "Alpha")
  ```
  Suggestion: Set `EXTENSION_ICONURL` and `EXTENSION_SCREENSHOTURLS` in `CMakeLists.txt` pointing to the raw GitHub URLs for `SlicerUPS.png` and `demo.png`.


## Reviewer summaries

### Claude Sonnet 5.5 (`anthropic/claude-sonnet-5.5`): minor issues
I read all the source files. I found no malicious behavior, telemetry, hidden network calls, or shell, eval or pickle use. Network traffic only goes to the user-supplied DICOMweb root. The extension installs no packages and has no import-time side effects. The one real defect is a path-traversal risk: server-supplied SOP Instance UIDs become local file names without validation. The extension is also minimally usable inside Slicer, because the module is hidden and has no GUI. The CMake RESOURCES directory handling and the fact that websocket-client is not bundled with Slicer could not be verified here. The entry uses `scm_revision` "main" (a branch), which is allowed. The MIT license is fine.
Not checked: Test files (tests/*.py) were not read.; I did not build the extension or run Slicer, so the RESOURCES directory handling is unverified.; I did not check behavior against a real UPS-RS server.; I did not confirm the contents of the commit at the main branch tip. The files listed were taken as given for commit 57644bd.; .coderabbit.yaml and the binary images were not inspected.
Questions for the author: Have you built and packaged the extension and confirmed that slicer_ups_client is importable from the installed module?; Do you plan to add a GUI, or is the extension intentionally scripting-only?

### Gemini 4 Argon (`google/gemini-4-argon`): minor issues
SlicerUPS provides a clean, dependency-light Python and CLI client for DICOMweb UPS-RS (PS3.18) with a 3D Slicer bridge (`SlicerUPS.import_outputs`) to load downloaded output DICOM instances into the MRML scene. The extension is MIT-licensed, has a valid CMake build configuration, and does not modify Slicer's Python environment at startup. Two non-blocking issues should be addressed: validating `instance_uid` in `download_outputs()` before constructing local file paths (`tmp / f"{instance_uid}.dcm"`), and fixing the `scheme:value` argument unpacking order in `scripts/run_ups.py`.

🟢 Recommend merge
Not checked: Did not execute the test suite or build the extension in a 3D Slicer build environment.; Did not test against a live DICOMweb UPS-RS server.
Questions for the author: In `scripts/run_ups.py`, `_resolve_code` parses `--code 99CLARUS:CT-ORGAN-SEG` as `value="99CLARUS", scheme="CT-ORGAN-SEG"`, which is the opposite of the README and help text (`scheme:value`). Was `scheme, _, value = args.code.partition(":")` (when `:` is present) intended?; Should `UPSClient.download_outputs` validate `instance_uid` (and `item_study` / `series_uid`) to ensure a server response cannot traverse directories when writing `<instance_uid>.dcm`?

### GPT-6.1 Terra (`openai/gpt-6.1-terra`): needs fixes
The reviewed source has a server-controlled output filename traversal that can overwrite files, and repository configuration contains instructions directed at an AI reviewer. The CLI also reverses procedure code components, and the Slicer result-loading bridge appears incompatible with Slicer's API. The exact catalog revision and installed package layout could not be verified. 🔴 Do not merge yet: fix the file-write vulnerability and reviewer-directed instructions, and verify the catalog entry and build.
Not checked: Could not resolve the supplied main branch to verify that it selects commit 57644bd63a2cf60c6cb7ca0801b719aa410d33ba or compare an earlier reviewed revision.; The complete Extensions Index entry, submission checklist and CI results were not available; essential metadata and index dependency settings remain unverified.; Could not inspect the external Slicer CMake macro or run a build to verify whether the three directory-valued RESOURCES entries are installed correctly.; No Slicer runtime or live DICOMweb server was available to execute the bridge, tests, or end-to-end protocol workflows.; The external dependencies' distribution terms and transitive dependency metadata were not independently inspected.
Questions for the author: Can you provide the complete catalog entry and a build artifact or CI result demonstrating installation of slicer_ups_client, scripts and hooks?

