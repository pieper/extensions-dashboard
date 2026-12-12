# AI review: DMSAAI

> **AI-generated review, not yet checked by a maintainer.** Several AI models (listed below) read this extension's source as text; nothing was run. Findings can be wrong. Quotes were checked automatically against the source; anything marked *unverified* may be invented. A Slicer maintainer's verdict, when there is one, is shown on the dashboard.

- Source: https://github.com/4burakfe/SlicerDMSAAI.git at commit `110ffec405a958b8cbcbbf0c5bb3c11b63f5c0c0`
- Context: Extensions Index catalog entry
- Panel: full (Claude Sonnet 5.5 (`anthropic/claude-sonnet-5.5`), GPT-6.1 Terra (`openai/gpt-6.1-terra`), Gemini 4 Argon (`google/gemini-4-argon`))
- Reviewed 2026-12-06T01:16:26Z; cost $0.82
- Could not read the submission of claude (a garbled tool call), so its ratings and findings are missing; its answers when re-checking disagreements are still used.

## Overall

| Criterion | claude | gemini | gpt |
|---|---|---|---|
| safety | unknown | ok | blocking |
| environment | unknown | ok | minor |
| packaging | unknown | ok | unknown |
| license | unknown | ok | unknown |
| soundness | unknown | ok | concern |
| utility | unknown | ok | minor |
| **overall** | minor issues | no concerns | needs fixes |

## What each reviewer says the extension does

- **claude**: DMSAAI is a 3D Slicer extension for Tc-99m DMSA renal cortical scintigraphy. It loads planar NM DICOM views, segments the kidneys with deep-learning models (MONAI/PyTorch), computes split renal function and runs classifier models, for nuclear medicine researchers.
- **gemini**: DMSAAI provides AI-powered renal cortical scintigraphy analysis for planar Tc-99m DMSA nuclear medicine studies in 3D Slicer. It is designed for nuclear medicine clinicians and researchers to perform automated kidney segmentation, split renal function (SRF) quantification, and AI-assisted kidney evaluation.
- **gpt**: DMSAAI analyzes planar Tc-99m DMSA kidney scintigraphy using automated segmentation, split renal function calculations, and AI-assisted evaluation. It is intended for researchers and nuclear medicine users working in 3D Slicer.

## Disagreements (start here)

### D1. Legacy PyTorch fallback deserializes model files with unrestricted pickle
severity dispute; category safety; raised by gemini, gpt; outcome after cross-examination: **real, minor (3 of 3)**
- **gemini** (minor, high confidence, quote verified) [`DMSAAI/DMSAAILib/networks.py:94`](https://github.com/4burakfe/SlicerDMSAAI/blob/110ffec405a958b8cbcbbf0c5bb3c11b63f5c0c0/DMSAAI/DMSAAILib/networks.py#L94): Weight files are downloaded from a mutable branch URL (https://raw.githubusercontent.com/4burakfe/DMSAAI/main/) without SHA-256 checksum verification, and if running on an older PyTorch (< 1.13) where weights_only is unsupported, _load falls back to unrestricted pickle deserialization via torch.load. In modern Slicer with PyTorch >= 1.13, weights_only=True mitigates arbitrary code execution, but pinning the download URL to an immutable commit/release tag and verifying SHA-256 hashes would protect against upstream repository compromise or corrupted downloads.
  ```
  def _load(model, path, device):
      import torch
      try:
          state = torch.load(path, map_location=device, weights_only=True)
      except TypeError:  # torch < 1.13
          state = torch.load(path, map_location=device)
  ```
  Suggestion: Pin WEIGHTS_BASE_URL to a specific release tag or commit hash and verify SHA-256 checksums of downloaded weight files before loading them.
- **gpt** (blocking, high confidence, quote verified) [`DMSAAI/DMSAAILib/networks.py:94`](https://github.com/4burakfe/SlicerDMSAAI/blob/110ffec405a958b8cbcbbf0c5bb3c11b63f5c0c0/DMSAAI/DMSAAILib/networks.py#L94): When a user's installed PyTorch does not support weights_only, inference loads downloaded or user-selected .pth files using unrestricted pickle. A malicious or substituted model file can execute arbitrary code in the Slicer process; downloaded files are taken from a moving branch without a verified digest.
  ```
  def _load(model, path, device):
      import torch
      try:
          state = torch.load(path, map_location=device, weights_only=True)
      except TypeError:  # torch < 1.13
          state = torch.load(path, map_location=device)
  ```
  Suggestion: Require a PyTorch version supporting safe weights-only loading and fail closed instead of falling back; pin and verify model file hashes or use a non-executable weights format.
- claude on re-check: **real: yes, minor**: networks.py:94-101 does fall back to torch.load without weights_only on TypeError (torch<1.13). Torch comes from the PyTorch extension (DMSAAI.py:646-693), which is modern and supports weights_only=True, so the fallback is practically unreachable. Weights are fetched from the mutable main branch URL (networks.py:11, urlretrieve at :192) without a checksum, but the source is the author's own repo. This is a hardening suggestion, not blocking.
- gpt on re-check: **real: yes, blocking**: DMSAAI/DMSAAILib/networks.py:94-99: `state = torch.load(path, map_location=device, weights_only=True)` followed by `except TypeError:  # torch < 1.13` and `state = torch.load(path, map_location=device)`. The unrestricted fallback can execute pickle payloads when weights_only is unsupported. Lines 11 and 183-193 show a mutable GitHub main URL and download without digest verification; DMSAAI/DMSAAI.py:224-227 also permits a user-chosen weights folder. A substituted checkpoint can execute code during inference on affected installations, a concrete safety issue. Remove the fallback or reject unsupported PyTorch and verify pinned weight digests. Not checked: actual PyTorch versions installed through Slicer's extension, remote model contents, and independent resolution of the requested commit.
- gemini on re-check: **real: yes, minor**: In DMSAAI/DMSAAILib/networks.py:11-12 and 183-193, model weights are downloaded from raw.githubusercontent.com/4burakfe/DMSAAI/main/ without hash verification. In networks.py:94-101, _load tries torch.load(..., weights_only=True) first and only falls back to torch.load(path, map_location=device) if TypeError is raised (torch < 1.13). In modern Slicer with PyTorch >= 1.13, weights_only=True is used by default. This is a minor hardening opportunity (pinning commit/release and checking SHA-256, or removing the <1.13 fallback), not a blocking defect.

### D2. Automatic selection can combine anterior and posterior views from different studies
single; category soundness; raised by gpt; outcome after cross-examination: **real, minor (3 of 3)**
- **gpt** (major, high confidence, quote verified) [`DMSAAI/DMSAAI.py:738`](https://github.com/4burakfe/SlicerDMSAAI/blob/110ffec405a958b8cbcbbf0c5bb3c11b63f5c0c0/DMSAAI/DMSAAI.py#L738): Scene detection selects the first node per view without matching patient or study identifiers; prepare then uses the selected anterior and posterior together for geometric-mean SRF. With multiple patients or studies loaded, the displayed patient is based on the posterior node and the calculated result can silently use an unrelated anterior image. This correctness issue is non-blocking under the index admission policy.
  ```
      def findViews(self, nodes):
          """First volume of each view (ANT, POST, obliques) among the nodes. Analysis nodes are skipped."""
          found = {}
          for node in nodes:
              if node is None or not node.IsA("vtkMRMLScalarVolumeNode") or node.GetAttribute(volumes.ATTR_ROLE):
                  continue
  ```
  Suggestion: Match patient and StudyInstanceUID before automatically pairing views, and warn or require explicit confirmation if matching metadata is unavailable.
- claude on re-check: **real: yes, minor**: DMSAAI.py:738-747 and 749-751 take the first (most recently added) node per view with no patient or study check. findObliques (753-768) does check patient and study, but ANT and POST do not. With several studies in the scene, the user could pair mismatched views. The selectors can be edited manually, so this is non-blocking.
- gpt on re-check: **real: yes, major**: DMSAAI/DMSAAI.py:738-746 says `"""First volume of each view (ANT, POST, obliques) among the nodes. Analysis nodes are skipped."""` and selects `if view in dicomviews.VIEW_KEYS and view not in found:` then `found[view] = node`, without identity matching. Lines 364-390 select both views and display `info = self.logic.patientInfo(postNode or self.antSelector.currentNode())`; lines 787-805 prepare both without checking patient or study. Lines 851-857 combine them for SRF. Different studies in the scene can therefore yield a silent mixed-study result. Major correctness feedback, non-blocking for admission. Not checked: runtime behavior in Slicer.
- gemini on re-check: **real: yes, minor**: In DMSAAI/DMSAAI.py:738-751, findViews and findViewsInScene pick the first volume for each view ("post", "ant", etc.) without checking that "ant" and "post" share PatientID and StudyDate, whereas findObliques (lines 753-768) explicitly checks ATTR_PATIENT_ID and ATTR_STUDY_DATE against postNode. However, the user can see and change the selected nodes in postSelector and antSelector (lines 375-380), so this is a minor soundness issue when multiple studies are loaded in the scene.

### D3. Geometric-mean ROI assumes anterior and posterior images are perfectly aligned
single; category soundness; raised by gpt; outcome after cross-examination: **real, minor (3 of 3)**
- **gpt** (major, high confidence, quote verified) [`DMSAAI/DMSAAILib/processing.py:112`](https://github.com/4burakfe/SlicerDMSAAI/blob/110ffec405a958b8cbcbbf0c5bb3c11b63f5c0c0/DMSAAI/DMSAAILib/processing.py#L112): The anterior ROI is the mirrored posterior ROI without registration or any alignment check. If acquisition positioning or field of view differs, anterior counts can be taken from the wrong pixels and geometric-mean SRF becomes inaccurate despite apparently valid output. This is non-blocking correctness feedback.
  ```
  def anterior_mask(posterior_mask):
      """The anterior view is the mirror image of the posterior view."""
      return np.fliplr(posterior_mask)
  ```
  Suggestion: Provide registration or an editable anterior ROI and warn users to verify its placement before interpreting geometric-mean results.
- claude on re-check: **real: yes, minor**: processing.py:112-114 returns np.fliplr of the posterior mask as the anterior ROI, with no registration. This is a deliberate design assumption of the method (the anterior view is a mirror image). It is only a limitation if the images are misaligned, and it is non-blocking.
- gpt on re-check: **real: yes, major**: DMSAAI/DMSAAILib/processing.py:112-114: `def anterior_mask(posterior_mask):`, `    """The anterior view is the mirror image of the posterior view."""`, `    return np.fliplr(posterior_mask)`. DMSAAI/DMSAAI.py:851-857 always applies that mask to the anterior image when available, and processing.py:217-223 uses those pixels in geometric-mean counts. Mismatched positioning, field of view or orientation can therefore give incorrect results; preprocessing independently crops and resamples both views (DMSAAI.py:790-801). No alignment validation is shown on this path. Major correctness feedback, non-blocking for admission. Not checked: real acquisition performance or registration accuracy.
- gemini on re-check: **real: yes, info**: In DMSAAI/DMSAAILib/processing.py:112-114 and 217-220, anterior_mask(posterior_mask) simply returns np.fliplr(posterior_mask) to compute geometric-mean split renal function. In dual-head planar DMSA scintigraphy, mirroring the posterior ROI onto the co-acquired anterior detector image is a standard domain assumption of the underlying DMSAAI algorithm, and the anterior ROI contour is displayed over the anterior view (DMSAAI/DMSAAI.py:861-864) so the user can visually inspect alignment. This is an info/minor methodological limitation, not a major code bug.

### D4. Rating of safety
rating dispute; category safety; raised by claude, gemini, gpt; outcome after cross-examination: **settled by the findings: minor (blocking, minor)**
Ratings: claude unknown, gemini ok, gpt blocking
- claude on re-check: **real: yes, minor**: I found no network use beyond downloading weights from the author's GitHub repo after user confirmation (DMSAAI.py:695-700), and no telemetry or data upload. pip installs of monai and einops happen only after confirmation (DMSAAI.py:670-677), and torch is not installed by the extension. The only issues are the unpinned weights URL and the legacy pickle fallback, both minor hardening points. I did not audit every file, so I rate safety ok to minor, not blocking.
- gpt on re-check: **rating blocking**: DMSAAI/DMSAAILib/networks.py:97-99: `state = torch.load(path, map_location=device, weights_only=True)`, `except TypeError:  # torch < 1.13`, `    state = torch.load(path, map_location=device)`. With a substituted checkpoint and an affected older PyTorch, inference can execute arbitrary pickle code; the file is downloaded from mutable main without a checksum (lines 11, 183-193). Checked network/download and deserialization searches and the weight-selection path. Not checked: external payload contents, supported PyTorch versions, runtime execution, or independently resolving commit 110ffec405a9.
- gemini on re-check: **rating minor**: Checked DMSAAI/DMSAAILib/networks.py:11, 94-101, 183-193 and DMSAAI/DMSAAI.py:411-446, 650-706. Dependencies and weights are installed/downloaded only after user confirmation, and torch.load uses weights_only=True on PyTorch >= 1.13. The unpinned branch URL without SHA-256 verification and the legacy torch < 1.13 fallback in networks.py:94-100 are minor safety hardening items.

### D5. Rating of soundness
rating dispute; category soundness; raised by claude, gemini, gpt; outcome after cross-examination: **settled: minor (concern, minor)**
Ratings: claude unknown, gemini ok, gpt concern
- claude on re-check: **real: yes, minor**: The structure looks reasonable: heavy imports are lazy (networks.py), errors are shown via tryWithErrorDisplay, and dependencies are installed with confirmation. The weaknesses are that anterior and posterior views are not matched across studies (DMSAAI.py:738-751) and that the mirrored anterior ROI is assumed to be aligned (processing.py:112-114). These are ordinary correctness limitations, so I rate soundness minor.
- gpt on re-check: **rating concern**: DMSAAI/DMSAAI.py:744-746: `view = volumes.guess_view_of_node(node)`, `if view in dicomviews.VIEW_KEYS and view not in found:`, `    found[view] = node`. The chosen ANT and POST can be from different studies; lines 851-857 mirror the posterior mask onto the anterior without alignment checks, affecting SRF. Inspected preparation, quantification, selectors and Testing/test_pipeline.py:103-113, which tests a perfectly mirrored synthetic example. These are non-blocking correctness concerns. Not checked: actual data, performance or tests in Slicer, and independent commit resolution.
- gemini on re-check: **rating minor**: Checked DMSAAI/DMSAAI.py:364-408, 738-868 and DMSAAI/DMSAAILib/processing.py:97-245. The module is well-structured, uses lazy imports, and handles errors cleanly; findViewsInScene not matching PatientID/StudyDate between ANT and POST (unlike findObliques in DMSAAI/DMSAAI.py:753-768) is a minor soundness issue.


## Findings from some reviewers

### Screenshot URL points to the standalone repo and root icon is 5 MB
info; packaging; raised by gemini
- **gemini** (info, high confidence, quote verified) [`CMakeLists.txt:11`](https://github.com/4burakfe/SlicerDMSAAI/blob/110ffec405a958b8cbcbbf0c5bb3c11b63f5c0c0/CMakeLists.txt#L11): EXTENSION_SCREENSHOTURLS points to https://raw.githubusercontent.com/4burakfe/DMSAAI/main/scr.jpg rather than this repository (4burakfe/SlicerDMSAAI), where scr.jpg is committed at the root. In addition, the root DMSAAI.png icon file is ~5 MB, which is quite large for an extension icon compared to DMSAAI/Resources/Icons/DMSAAI.png (~710 KB).
  ```
  set(EXTENSION_ICONURL "https://raw.githubusercontent.com/4burakfe/SlicerDMSAAI/main/DMSAAI.png")
  set(EXTENSION_SCREENSHOTURLS "https://raw.githubusercontent.com/4burakfe/DMSAAI/main/scr.jpg")
  ```
  Suggestion: Point EXTENSION_SCREENSHOTURLS to https://raw.githubusercontent.com/4burakfe/SlicerDMSAAI/main/scr.jpg and consider downscaling or compressing the root DMSAAI.png icon.


## Reviewer summaries

### Claude Sonnet 5.5 (`anthropic/claude-sonnet-5.5`): minor issues
I read all the Python modules, both CMakeLists files, the README, the license and the catalog entry. I found no malicious behavior, telemetry or hidden network use. PyTorch is correctly delegated to the PyTorch extension (it is in both build_dependencies and EXTENSION_DEPENDS). MONAI and einops are pip-installed only after a confirmation dialog. The MIT license is present. Model weights (~140 MB) are downloaded after confirmation from a mutable branch of a different repository, with no integrity check, and their license was not verified. The CMake screenshot URL points at the wrong repository and the icon is 5 MB, which are minor issues. Long-running work (downloads, inference) runs on the GUI thread. The catalog entry uses the branch "main", which is acceptable. No blocking issues found.

### Gemini 4 Argon (`google/gemini-4-argon`): no concerns
DMSAAI is a well-structured, clean 3D Slicer port of the author's Tc-99m DMSA renal cortical scintigraphy analysis tool. It follows Slicer best practices: it relies on the PyTorch extension (`PyTorchUtils`) rather than installing `torch` via pip, prompts the user before installing `monai` and `einops` or downloading model weights, avoids `opencv-python` by implementing bilinear interpolation in NumPy, and loads checkpoints safely with `weights_only=True`. Licensing (MIT) and build configuration are complete and accurate.

🟢 Recommend merge
Not checked: Contents of the external model weight files (.pth) hosted at https://github.com/4burakfe/DMSAAI and the license of that external repository.; Binary image content of DMSAAI.png (5 MB), scr.jpg, and banner1-4.jpg.

### GPT-6.1 Terra (`openai/gpt-6.1-terra`): needs fixes
The extension has useful documentation, tests, and an MIT license for its own code. However, its legacy PyTorch fallback can deserialize attacker-controlled model files with unrestricted pickle. Automatic view selection can also combine studies from different patients, producing invalid results; this is non-blocking correctness feedback under the index policy. The model weights and their distribution terms, remote revision resolution, and actual builds could not be verified. 🔴 Do not merge yet: remove the unsafe deserialization fallback and verify the external model payload and its distribution permission.
Not checked: Remote GitHub repository and catalog branch could not be independently accessed or resolved to the supplied commit 110ffec405a958b8cbcbbf0c5bb3c11b63f5c0c0; exact revision of the provided checkout is not independently verified.; External model files, their integrity, availability, provenance, and applicable distribution terms were unavailable.; Resolved MONAI and einops dependency metadata and effects on the shared Python environment were not verified.; No Slicer build, runtime inference, network access, tests, or CI results were run or inspected.; Binary images and color-map data were not audited for content; repository history and submission checklist were unavailable.
Questions for the author: Where are the license and redistribution terms for all downloaded model weights, and can an immutable release and checksums be provided?; Can safe weight loading be required for every supported PyTorch version?

