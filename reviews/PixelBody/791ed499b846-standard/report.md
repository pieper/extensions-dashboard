# AI review: PixelBody

> **AI-generated review, not yet checked by a maintainer.** Several AI models (listed below) read this extension's source as text; nothing was run. Findings can be wrong. Quotes were checked automatically against the source; anything marked *unverified* may be invented. A Slicer maintainer's verdict, when there is one, is shown on the dashboard.

- Source: https://github.com/PixelBody/SlicerPixelBody.git at commit `791ed499b84630f89993e311719e6552912ebd61`
- Context: pull request 2477 to the Extensions Index
- Panel: standard (Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`), Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`), DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`), Claude Haiku 5.5, code only (`anthropic/claude-haiku-5.5`))
- Reviewed 2026-12-16T14:57:40Z; cost $0.07

## Overall

| Criterion | deepseek | flash-lite | haiku |
|---|---|---|---|
| safety | ok | ok | ok |
| environment | ok | ok | ok |
| packaging | ok | ok | minor |
| license | ok | ok | ok |
| soundness | minor | ok | minor |
| utility | ok | ok | ok |
| **overall** | minor issues | no concerns | minor issues |

## What each reviewer says the extension does

- **deepseek**: PixelBody is a Slicer module that exports the visible segments/models (and optionally de-identified CT/MR/PET slices) of the current scene to the commercial PixelBody web service and returns a shareable link. It targets clinicians who want to show 3D models and case images to colleagues for communication and teaching, not diagnosis.
- **flash-lite**: PixelBody is a 3D Slicer scripted loadable module that allows users to share 3D models and segments (along with optionally de-identified DICOM reference images and markups) via private web links through the PixelBody online service.
- **haiku**: PixelBody is a Slicer module that uploads the visible segments and models of a scene, optionally with de-identified reference CT/MR/PET slices, to the PixelBody online service so clinicians can view a private web link for communication and teaching. It is for users who hold a PixelBody account and want to share 3D models from Slicer.

## Automatic checks (no AI; no vote removes these)

- **defect**: Reads credentials or secrets of the user, [`PixelBody/PixelBodyLib/upload.py:40`](https://github.com/PixelBody/SlicerPixelBody/blob/791ed499b84630f89993e311719e6552912ebd61/PixelBody/PixelBodyLib/upload.py#L40): `credentials a ~/.netrc file may hold for the same host."""`

## Findings from some reviewers

### Failure to start the upload subprocess is not handled
minor; soundness; raised by deepseek, haiku
- **deepseek** (minor, medium confidence, quote verified) [`PixelBody/PixelBody.py:346`](https://github.com/PixelBody/SlicerPixelBody/blob/791ed499b84630f89993e311719e6552912ebd61/PixelBody/PixelBody.py#L346): If PythonSlicer cannot be found or the child exits before reading stdin (e.g. the module is not importable from that cwd), Popen or the stdin write raises OSError/BrokenPipeError. startProcess is called at the end of onShare outside any try block, so the exception escapes into the Qt slot and the panel is left with a stale status and no error message for the user.
  ```
          process = subprocess.Popen([python, "-m", "PixelBodyLib.upload", jobPath],
                                      cwd=os.path.dirname(os.path.abspath(__file__)), stdin=subprocess.PIPE,
                                      stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, creationflags=flags)
          process.stdin.write((token + "\n").encode("utf-8"))
  ```
  Suggestion: Wrap startUpload in try/except and report a local_error message, discarding or keeping the plan as appropriate.
- **haiku** (minor, medium confidence, quote verified) [`PixelBody/PixelBody.py:346`](https://github.com/PixelBody/SlicerPixelBody/blob/791ed499b84630f89993e311719e6552912ebd61/PixelBody/PixelBody.py#L346): If the child process fails before it writes result.json (for example a Python import error in the Slicer environment), the user sees only 'local_error' and no traceback, which makes support hard. The privacy trade-off is deliberate, since the logs could contain patient-related text, but there is no diagnostic path.
  ```
  process = subprocess.Popen([python, "-m", "PixelBodyLib.upload", jobPath],
                             cwd=os.path.dirname(os.path.abspath(__file__)), stdin=subprocess.PIPE,
                             stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, creationflags=flags)
  ```
  Suggestion: Consider writing a sanitized error type (no content) to a log file in the job folder for support, or documenting how to reproduce.

### Module self-test clears the user's MRML scene without warning
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`PixelBody/PixelBody.py:858`](https://github.com/PixelBody/SlicerPixelBody/blob/791ed499b84630f89993e311719e6552912ebd61/PixelBody/PixelBody.py#L858): Running the self-test from Reload & Test (or tests/slicer_selftest.py without --testing) wipes the currently open scene, including unsaved segmentations, with no confirmation. This is the usual Slicer test convention, but here it can discard a user's work in one click.
  ```
      def setUp(self):
          slicer.mrmlScene.Clear()
          self.results = getattr(self, "results", {})
  ```
  Suggestion: Ask for confirmation before clearing, or run the self-test in a temporary scene.

### Non-linear parent transform skips the reflection/winding fix
minor; soundness; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`PixelBody/PixelBody.py:309`](https://github.com/PixelBody/SlicerPixelBody/blob/791ed499b84630f89993e311719e6552912ebd61/PixelBody/PixelBody.py#L309): pointsToFrame returns matrix=None for non-linear (grid/warp) transforms, so mesh_to_lps receives no matrix and cannot detect a reflection; a warped transform that mirrors the mesh would be exported with inverted winding and inward normals. Only affects scenes with non-linear transforms on the model or segmentation.
  ```
                  moved, matrix = self.pointsToFrame(vertices, node.GetParentTransformNode(), targetParent)
                  lps, triangles = geometry.mesh_to_lps(vertices if matrix is not None else moved, triangles, matrix)
  ```
  Suggestion: Detect handedness from the transformed triangle orientation (e.g. compare signed volume before/after) and reverse the winding when it flips.

### scm_revision points to moving branch 'main'
minor; packaging; raised by haiku; **quote not found in source**
- **haiku** (minor, medium confidence, quote quote not found) [`PixelBody/PixelBody.py`](https://github.com/PixelBody/SlicerPixelBody/blob/791ed499b84630f89993e311719e6552912ebd61/PixelBody/PixelBody.py): The catalog entry tracks a branch, so the built source can change without a catalog update. AGENTS.md allows branch references, but the exact reviewed commit (791ed499...) is not pinned in the entry, so the reviewed code and the built code may differ later.
  ```
  "scm_revision": "main",
  ```
  Suggestion: Pin scm_revision to the reviewed commit hash (791ed499b84630f89993e311719e6552912ebd61) or confirm the maintainers accept tracking main.

### Images are included by default (opt-out rather than opt-in)
info; utility; raised by deepseek
- **deepseek** (info, high confidence, quote verified) [`PixelBody/PixelBody.py:571`](https://github.com/PixelBody/SlicerPixelBody/blob/791ed499b84630f89993e311719e6552912ebd61/PixelBody/PixelBody.py#L571): The most sensitive payload (image slices) is ticked by default. It is mitigated by the review dialog, which lists the slice count and requires the declaration checkbox plus, for head studies, a separate face-reconstruction confirmation, but a user who clicks through quickly sends more than they may intend.
  ```
          self.imagesBox = qt.QCheckBox(_("Include the images (de-identified on this computer)"))
          self.imagesBox.checked = True
  ```
  Suggestion: Consider leaving the images unticked by default, or make the review dialog's image line more prominent.

### Mechanical 'reads credentials' flag is a false positive: the code deliberately bypasses ~/.netrc
info; safety; raised by deepseek, haiku
- **deepseek** (info, high confidence, quote verified) [`PixelBody/PixelBodyLib/upload.py:38`](https://github.com/PixelBody/SlicerPixelBody/blob/791ed499b84630f89993e311719e6552912ebd61/PixelBody/PixelBodyLib/upload.py#L38): The flagged text is a docstring, not a credential read. The class only writes the PixelBody token into the Authorization header, and passing it via `auth=` is what stops requests from substituting credentials found in ~/.netrc. tests/test_run_upload.py:112-116 asserts exactly this behaviour. No user credential is read, logged or transmitted.
  ```
  class BearerAuth:
      """Sets the token through `auth=`: otherwise requests would replace our header with the
      credentials a ~/.netrc file may hold for the same host."""
  ```
  Suggestion: No change needed; the comment could be reworded to avoid tripping secret scanners.
- **haiku** (info, high confidence, quote verified) [`PixelBody/PixelBodyLib/upload.py:38`](https://github.com/PixelBody/SlicerPixelBody/blob/791ed499b84630f89993e311719e6552912ebd61/PixelBody/PixelBodyLib/upload.py#L38): The string is a docstring that explains why the code prevents netrc credentials from being used. The code reads no credentials. The Bearer header is set through auth=, so requests does not apply netrc, and the token cannot be replaced by a netrc entry. This looks like careful design, not concealment.
  ```
  class BearerAuth:
      """Sets the token through `auth=`: otherwise requests would replace our header with the
      credentials a ~/.netrc file may hold for the same host."""
  ```
  Suggestion: No change needed. Could note in the docstring that netrc is suppressed by passing auth=.

### Server-supplied error text is shown in a QLabel that may render rich text
info; soundness; raised by deepseek
- **deepseek** (info, medium confidence, quote verified) [`PixelBody/PixelBody.py:820`](https://github.com/PixelBody/SlicerPixelBody/blob/791ed499b84630f89993e311719e6552912ebd61/PixelBody/PixelBody.py#L820): The detail string comes from the PixelBody server (upload.py:247-253) and is placed into a QLabel without setTextFormat(PlainText); Qt auto-detects HTML, so a server or proxy response could inject markup into the panel. Cosmetic/robustness only, no script execution.
  ```
              if result.get("detail"):
                  text += "\n" + _("Server message:") + " " + str(result["detail"])
  ```
  Suggestion: Call self.statusLabel.setTextFormat(qt.Qt.PlainText) or escape the detail.

### quiet_pydicom temporarily disables the global pydicom logger and validation
info; environment; raised by deepseek
- **deepseek** (info, high confidence, quote verified) [`PixelBody/PixelBodyLib/dicom_anon.py:84`](https://github.com/PixelBody/SlicerPixelBody/blob/791ed499b84630f89993e311719e6552912ebd61/PixelBody/PixelBodyLib/dicom_anon.py#L84): The intent is good (keep PHI out of Slicer's log) and both settings are restored in `finally`, but while the block runs, any other thread reading DICOM through pydicom also loses its warnings and validation. The effect is short-lived and scoped to one call, not to import or startup.
  ```
      logger, settings = logging.getLogger("pydicom"), getattr(config, "settings", None)
      disabled, mode = logger.disabled, getattr(settings, "reading_validation_mode", None)
      with warnings.catch_warnings():
          warnings.simplefilter("ignore")
          logger.disabled = True
  ```
  Suggestion: Optionally note the limitation in the docstring, or use a per-dataset validation mode where pydicom supports it.


## Reviewer summaries

### DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`): minor issues
Well-structured ScriptedLoadableModule with a genuinely careful local de-identification layer (allow-list DICOM rebuild, salted UID remapping, PHI screening of free text, explicit review dialog with declaration and head-image confirmation). Data leaves the computer only after the user presses "Send to PixelBody"; the destination, payload and privacy/terms links are disclosed in the README, module help and review dialog. No package installation, no import-time side effects, no eval/pickle, no shell. Apache-2.0 license present, CMake installs every imported Python file, EXTENSION_DEPENDS matches build_dependencies. The mechanical "reads credentials" flag is a false positive: the docstring explains why `auth=` is used so requests does *not* pick up ~/.netrc credentials. Remaining issues are minor soundness items.
Not checked: The remote repository at commit 791ed499b84630f89993e311719e6552912ebd61 could not be fetched; I reviewed the file contents supplied with the request, which match the listed file tree. The catalog entry selects scm_revision "main", so any approval covers only the reviewed snapshot.; The PixelBody service itself (dicom.pixelbody.cl), its privacy policy and terms of use, and the server-side second de-identification pass were not accessible and were not verified.; No tests were run (no execution environment); the pytest suite and tests/slicer_selftest.py were read but not executed.; Behaviour on macOS and Linux (DPAPI path, file permissions, PythonSlicer discovery) was not verified; README.md:114 states it is untested there.
Questions for the author: The catalog entry uses scm_revision "main" rather than a tag or commit; do you intend to keep tracking the branch, and is the reviewed commit 791ed499 the one you want approved?; Does the PixelBody service's privacy policy permit storing de-identified studies outside Chile/EU, and is that stated to the user before the first upload?; Should the self-test warn before clearing the current MRML scene?

### Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`): no concerns
PixelBody is a well-engineered and robust 3D Slicer extension. It implements rigorous local DICOM anonymization, PHI screening of user-entered text, secure local token storage (with Windows DPAPI support), and an explicit multi-step user review and consent workflow before uploading models and data to the PixelBody online service. The code adheres to 3D Slicer conventions, includes extensive unit tests, and provides clear disclaimers regarding its non-diagnostic utility. No security, packaging, or environmental concerns were found.
Not checked: External server backend code outside of the extension repository

### Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`): minor issues
I found no malicious or concealed behaviour. Network upload happens only after an explicit review and confirmation in the GUI, with TLS verification, no redirects and a Bearer token passed on stdin. Dependencies are bundled with Slicer, there is no import-time installation, and the license is Apache-2.0. The mechanical netrc flag is a false positive: the code blocks netrc credentials from replacing its header. Remaining issues are minor: the catalog uses a moving branch ('main') and I could not verify the commit, and error details from the upload subprocess are discarded. I did not read the tests directory in full or run anything.
Not checked: Did not verify that commit 791ed499b84630f89993e311719e6552912ebd61 exists or matches the file contents shown; the source repository was not fetched.; tests/ directory (test_*.py, slicer_selftest.py, stub_server.py, conftest.py) was not read beyond the grep hit, so test quality and CI status are unverified.; The remote service (dicom.pixelbody.cl), its privacy terms and its handling of uploaded data were not inspected.; PixelBody/PixelBodyLib/dicom_anon.py de-identification completeness against PS3.15 was only read at the code level, not validated with real DICOM data.; Screenshots and the icon were not visually reviewed; no CI reports were available.; Nothing was executed; the Slicer self-test and pytest suite were not run.
Questions for the author: Can scm_revision be pinned to a specific commit for reproducible builds?; Is there a CI workflow for the pytest and Slicer self-tests, and what is its status?; What is the retention policy on the PixelBody server for uploaded images and models, and is it documented in the privacy policy linked from the module?

