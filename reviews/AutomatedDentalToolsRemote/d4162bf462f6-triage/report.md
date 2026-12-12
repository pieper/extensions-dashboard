# AI review: AutomatedDentalToolsRemote

> **AI-generated review, not yet checked by a maintainer.** Several AI models (listed below) read this extension's source as text; nothing was run. Findings can be wrong. Quotes were checked automatically against the source; anything marked *unverified* may be invented. A Slicer maintainer's verdict, when there is one, is shown on the dashboard.

- Source: https://github.com/DCBIA-OrthoLab/SlicerAutomatedDentalToolsRemote.git at commit `d4162bf462f69eea743baa58689930445d25bf96`
- Context: Extensions Index catalog entry
- Panel: triage (Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`), Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`), DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`))
- Reviewed 2026-12-09T06:27:16Z; cost $0.10
- Could not read the submission of haiku (a garbled tool call), so its ratings and findings are missing; its answers when re-checking disagreements are still used.

## Overall

| Criterion | deepseek | flash-lite | haiku |
|---|---|---|---|
| safety | concern | ok | unknown |
| environment | blocking | ok | unknown |
| packaging | ok | ok | unknown |
| license | unknown | ok | unknown |
| soundness | minor | ok | unknown |
| utility | ok | ok | unknown |
| **overall** | needs fixes | no concerns | needs fixes |

## What each reviewer says the extension does

- **deepseek**: A cloud client for the Automated Dental Tools suite: each module (ALI, ASO, AREG, AMASSS, VFACE, Crown_Seg, FlexReg, ...) is a thin Slicer panel that uploads dental CBCT/IOS scans to a remote inference server and loads the returned landmarks, segmentations and meshes. It also ships a local LLM "agent" (AgentRemote/Agent_CLIRemote) and a server-deployment module (SlicerCloud).
- **flash-lite**: Provides thin cloud-client Slicer modules for Automated Dental Tools (such as ALI, ASO, AREG, VFACE, FlexReg, and ServerTools), delegating computation to a remote server while providing interactive UI panels, automated landmark loading, and visualization utilities.
- **haiku**: A Slicer extension bundle of thin "remote" panels that send user data to a remote Automated Dental Tools inference server and display results, plus a few local helpers (VISU viewer, FlexReg engine that downloads pinned SADT-VISOR code, a Medical Data Anonymizer, an Agent module). It is for orthodontic/dental researchers and clinicians using Slicer.

## Disagreements (start here)

### D1. AgentRemote pins numpy<2 and installs sentence-transformers (torch from PyPI) into Slicer's interpreter
partial; category environment; raised by deepseek, haiku; outcome after cross-examination: **not re-checked**
- **deepseek** (blocking, high confidence, quote verified) [`AgentRemote/AgentRemote.py:961`](https://github.com/DCBIA-OrthoLab/SlicerAutomatedDentalToolsRemote/blob/d4162bf462f69eea743baa58689930445d25bf96/AgentRemote/AgentRemote.py#L961): CheckDependencies() calls slicer.util.pip_install(package) for each entry (line 972). `numpy<2` is an exact pin/downgrade of a package Slicer bundles, which the index policy names explicitly as a change to request; `sentence-transformers` declares torch as a dependency, so pip will pull a PyPI torch wheel into Slicer's site-packages instead of using the Slicer PyTorch extension (PyTorchUtils). The comment at lines 958-960 confirms the intent: "Agent_CLI.py runs as a separate 'python-real' CLI process, but it shares Slicer's site-packages, so pip-installing here makes these importable there too." Every other extension in the same Slicer install is affected, including for users who never open AgentRemote.
  ```
          packages = [
              "ollama",
              "pyyaml",
              "transformers<4.53.0",
              "numpy<2",
              "sentence-transformers",
  ```
  Suggestion: Drop the numpy pin and the transformers pin from the install list; install torch only through the Slicer PyTorch extension (add PyTorchUtils to build_dependencies and EXTENSION_DEPENDS) and let sentence-transformers resolve against it. If a numpy<2 requirement is real, it must be solved by not depending on the package, not by downgrading Slicer's numpy.
- **haiku** (major, high confidence, quote verified) [`AgentRemote/AgentRemote.py:964`](https://github.com/DCBIA-OrthoLab/SlicerAutomatedDentalToolsRemote/blob/d4162bf462f69eea743baa58689930445d25bf96/AgentRemote/AgentRemote.py#L964): CheckDependencies() calls slicer.util.pip_install for transformers<4.53.0 and numpy<2 and sentence-transformers. Downgrading numpy and pinning transformers in Slicer's own environment can break Slicer and other extensions, and this is what the rubric flags as a bundled-package downgrade. It runs from a Check button, not at startup, which limits but does not remove the impact.
  ```
  "transformers<4.53.0",
              "numpy<2",
              "sentence-transformers",
          ]
  ```
  Suggestion: Remove the numpy and transformers pins from Slicer's environment; run the agent's dependencies in a separate virtualenv or a server; never downgrade Slicer-bundled numpy.

### D2. Medical_Data_Anonymizer installs unpinned pandas and eight other packages into Slicer's interpreter
partial; category environment; raised by deepseek, haiku; outcome after cross-examination: **not re-checked**
- **deepseek** (major, medium confidence, quote verified) [`Medical_Data_Anonymizer_ModuleRemote/Medical_Data_Anonymizer_ModuleRemote.py:398`](https://github.com/DCBIA-OrthoLab/SlicerAutomatedDentalToolsRemote/blob/d4162bf462f69eea743baa58689930445d25bf96/Medical_Data_Anonymizer_ModuleRemote/Medical_Data_Anonymizer_ModuleRemote.py#L398): Nine unpinned pip_install calls run against Slicer's shared Python. `pandas` is a package Slicer bundles; installing it unpinned can upgrade or downgrade the version Slicer and other extensions were built against. presidio-analyzer/presidio-anonymizer additionally pull their own large dependency trees (spacy models, etc.) into the same interpreter. I did not read the surrounding function, so I cannot confirm whether this runs at import or only on a button press — either way the effect on the shared environment is the same.
  ```
          slicer.util.pip_install('presidio-analyzer')
          slicer.util.pip_install('presidio-anonymizer')
          slicer.util.pip_install('pandas')
  ```
  Suggestion: Move these into a dedicated environment (SlicerConda / a separate interpreter invoked as a CLI), or at minimum pin nothing that Slicer bundles and ask the user before installing.
- **haiku** (major, high confidence, quote verified) [`Medical_Data_Anonymizer_ModuleRemote/Medical_Data_Anonymizer_ModuleRemote.py:398`](https://github.com/DCBIA-OrthoLab/SlicerAutomatedDentalToolsRemote/blob/d4162bf462f69eea743baa58689930445d25bf96/Medical_Data_Anonymizer_ModuleRemote/Medical_Data_Anonymizer_ModuleRemote.py#L398): install_dependencies() runs slicer.util.pip_install for presidio-analyzer, presidio-anonymizer, pandas, python-docx, pdfplumber, odfpy, lxml, langdetect, reportlab, then downloads a spaCy model via spacy.cli.download. These modify Slicer's shared site-packages for every user of Slicer, not just users of this module, and pandas/lxml can overwrite or conflict with versions Slicer relies on. The install is not gated on a clear size or consent prompt beyond the button click.
  ```
  slicer.util.pip_install('presidio-analyzer')
              slicer.util.pip_install('presidio-anonymizer')
              slicer.util.pip_install('pandas')
              slicer.util.pip_install('python-docx')
  ```
  Suggestion: Install into a dedicated environment or isolate the dependencies; do not pin or pull pandas/lxml into Slicer's interpreter; document the packages and the environment impact to the user before installing; move the spaCy model download behind explicit confirmation.

### D3. Rating of safety
rating dispute; category safety; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by the findings: ok (concern, ok)**
Ratings: deepseek concern, flash-lite ok, haiku unknown

### D4. Rating of environment
rating dispute; category environment; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by the findings: ok (blocking, ok)**
Ratings: deepseek blocking, flash-lite ok, haiku unknown


## Findings from some reviewers

### Catalog entry tracks branch 'main' instead of a fixed commit
major; soundness; raised by haiku; **quote not found in source**
- **haiku** (major, high confidence, quote quote not found) no file cited: scm_revision is 'main', so the index builds whatever commit is at the tip at build time. The source reviewed here is at commit d4162bf, but the catalog does not pin it, so a later push could change the code without review. Branch references are allowed by policy but are a concern for an extension that executes downloaded code.
  ```
  "scm_revision": "main",
  ```
  Suggestion: Pin scm_revision to the reviewed commit d4162bf462f69eea743baa58689930445d25bf96 or a release tag, and update it deliberately.

### AgentRemote executes LLM-proposed CLI arguments via subprocess
minor; safety; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`AgentRemote/AgentRemote.py:766`](https://github.com/DCBIA-OrthoLab/SlicerAutomatedDentalToolsRemote/blob/d4162bf462f69eea743baa58689930445d25bf96/AgentRemote/AgentRemote.py#L766): runToolWithRepair() runs `current_cli_args`, which come from build_cli_args() over parameters the local LLM extracted from free-text, and re-runs them after the LLM proposes a repair. It is a list with no shell=True, so there is no shell metacharacter injection, and the program name comes from the manifest rather than the model — but the model does choose the arguments of a process that runs with the user's privileges on their data. A prompt-injected or hallucinated argument (e.g. an output path) is executed without the user reading it first; the code does show a Yes/No confirmation before each retry, which limits the exposure.
  ```
                  result = subprocess.run(current_cli_args, capture_output=True, text=True)
  ```
  Suggestion: Show the full argv to the user for confirmation before the first run as well as before repairs, and validate that path arguments stay inside the chosen input/output folders.

### AgentRemote tells users to run pip_install by hand to fix dependency errors
minor; safety; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`AgentRemote/AgentRemote.py:731`](https://github.com/DCBIA-OrthoLab/SlicerAutomatedDentalToolsRemote/blob/d4162bf462f69eea743baa58689930445d25bf96/AgentRemote/AgentRemote.py#L731): _suggestFixFor() surfaces remediation text that instructs the user to downgrade transformers and numpy inside Slicer's own interpreter. This propagates the same shared-environment hazard as the CheckDependencies finding, and does so in a message the user is likely to copy verbatim.
  ```
                  "or run manually in Slicer's Python console: "
                  "slicer.util.pip_install('transformers<4.53.0')"
  ```
  Suggestion: Remove the manual pip_install suggestions; point at the PyTorch extension / a dedicated environment instead.

### Agent_CLIRemote downloads a HuggingFace cross-encoder model at runtime without integrity checking
minor; safety; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`Agent_CLIRemote/Agent_CLIRemote_utils/utils.py:52`](https://github.com/DCBIA-OrthoLab/SlicerAutomatedDentalToolsRemote/blob/d4162bf462f69eea743baa58689930445d25bf96/Agent_CLIRemote/Agent_CLIRemote_utils/utils.py#L52): The first agent request silently fetches model weights from huggingface.co into the user's cache. Unlike the FlexReg path, there is no pinned revision or hash, so whatever the upstream repo serves at that moment is loaded. It is a well-known public model and the data is only the user's prompt text, so the exposure is limited, but it is an unpinned network payload.
  ```
              from sentence_transformers import CrossEncoder
              _cross_encoder_model = CrossEncoder("cross-encoder/ms-marco-MiniLM-L-6-v2")
  ```
  Suggestion: Pin the model to a specific revision and record its hash, as FlexRegRemoteLib/release_manifest.py does.

### Large dead-code trees remain in the shipped source
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`CMakeLists.txt:32`](https://github.com/DCBIA-OrthoLab/SlicerAutomatedDentalToolsRemote/blob/d4162bf462f69eea743baa58689930445d25bf96/CMakeLists.txt#L32): MRI2CBCTRemote (102 KB module plus 9 utils), AREGRemote/AREGRemote_Method (5 files), VFACERemote/VFACE_utils (8 files, ~350 KB) and MRI2CBCT_CLIRemote are present but unbuilt. They are not installed, so they cannot run, but they carry the extension's only forbidden install patterns and they are what a future contributor will copy from. The CMakeLists comments themselves note that ALI_Method and ASO_Method were deleted for exactly this reason.
  ```
  # MRI2CBCTRemote and MRI2CBCT_CLIRemote are kept in the tree but not built:
  # they stay out until MRI2CBCT is ported to the tool server.
  ```
  Suggestion: Delete the unbuilt trees, or move them to a branch, rather than keeping them in the shipped source.

### Licence is the 3D Slicer BSD-style agreement; reviewed only the header
minor; license; raised by haiku
- **haiku** (minor, medium confidence, quote verified) [`LICENSE.txt:3`](https://github.com/DCBIA-OrthoLab/SlicerAutomatedDentalToolsRemote/blob/d4162bf462f69eea743baa58689930445d25bf96/LICENSE.txt#L3): LICENSE.txt and the README point to the 3D Slicer licence. I read only the first lines; I did not confirm the grant covers redistribution of the downloaded SADT-VISOR code or the bundled files in this extension.
  ```
  The 3D Slicer license below is a BSD style license, with extensions
  to cover contributions and other issues specific to 3D Slicer.
  ```
  Suggestion: Confirm the licence terms for downloaded third-party code (SADT-VISOR) are compatible with redistribution.

### Several modules remain in the tree but are not built, and MRI2CBCT still pip-installs torch from a PyTorch index
minor; packaging; raised by deepseek, haiku
- **deepseek** (info, high confidence, quote verified) [`MRI2CBCTRemote/MRI2CBCTRemote.py:117`](https://github.com/DCBIA-OrthoLab/SlicerAutomatedDentalToolsRemote/blob/d4162bf462f69eea743baa58689930445d25bf96/MRI2CBCTRemote/MRI2CBCTRemote.py#L117): This is exactly the pattern the policy forbids (exact torch pin, PyTorch index URL, not through PyTorchUtils). It does not reach users today because CMakeLists.txt lines 32-33 keep MRI2CBCTRemote and MRI2CBCT_CLIRemote out of the build, but the file is in the shipped source tree and would be reinstated verbatim when the module is "ported to the server".
  ```
          pip_install("torch==2.2.0 --index-url https://download.pytorch.org/whl/cu118")
  ```
  Suggestion: Delete the file or replace the install with PyTorchUtils before the module is re-enabled.
- **haiku** (minor, medium confidence, quote verified) [`MRI2CBCTRemote/MRI2CBCTRemote.py:117`](https://github.com/DCBIA-OrthoLab/SlicerAutomatedDentalToolsRemote/blob/d4162bf462f69eea743baa58689930445d25bf96/MRI2CBCTRemote/MRI2CBCTRemote.py#L117): CMakeLists.txt comments say MRI2CBCTRemote is not built, yet MRI2CBCTRemote.py contains pip_install("torch==2.2.0 --index-url https://download.pytorch.org/whl/cu118"). Because the file is not in the build it does not ship, but it signals that PyTorch is not installed through the PyTorch extension, which the policy flags if it returns.
  ```
  pip_install("torch==2.2.0 --index-url https://download.pytorch.org/whl/cu118")
  ```
  Suggestion: Delete or quarantine the unbuilt MRI2CBCT module, or route torch through the PyTorch extension before it is re-enabled.

### Warnings silenced globally at module import in the anonymizer
minor; safety; raised by haiku
- **haiku** (minor, high confidence, quote verified) [`Medical_Data_Anonymizer_ModuleRemote/Medical_Data_Anonymizer_ModuleRemote.py:27`](https://github.com/DCBIA-OrthoLab/SlicerAutomatedDentalToolsRemote/blob/d4162bf462f69eea743baa58689930445d25bf96/Medical_Data_Anonymizer_ModuleRemote/Medical_Data_Anonymizer_ModuleRemote.py#L27): warnings.filterwarnings('ignore') runs at import time of the module, which suppresses warnings process-wide for all of Slicer and other extensions, not just this module.
  ```
  # Suppress warnings before importing Presidio
  warnings.filterwarnings('ignore')
  ```
  Suggestion: Scope the filter with warnings.catch_warnings() around the Presidio import only.

### Catalog category does not match the CMakeLists EXTENSION_CATEGORY
info; packaging; raised by deepseek
- **deepseek** (info, high confidence, quote verified) [`CMakeLists.txt:8`](https://github.com/DCBIA-OrthoLab/SlicerAutomatedDentalToolsRemote/blob/d4162bf462f69eea743baa58689930445d25bf96/CMakeLists.txt#L8): The catalog entry declares "category": "SlicerCMF" while the extension's own CMakeLists declares "Orthodontics". The index uses the catalog value, so this is cosmetic, but the two disagree and one of them is stale.
  ```
  set(EXTENSION_CATEGORY "Orthodontics")
  ```
  Suggestion: Align the two values.

### Download of pinned FlexReg code is verified by sha256 and https only
info; safety; raised by haiku
- **haiku** (info, medium confidence, quote verified) [`FlexRegRemote/FlexRegRemoteLib/engine.py:105`](https://github.com/DCBIA-OrthoLab/SlicerAutomatedDentalToolsRemote/blob/d4162bf462f69eea743baa58689930445d25bf96/FlexRegRemote/FlexRegRemoteLib/engine.py#L105): engine._download refuses non-https URLs and redirects, and verified_import hashes each file before exec. This is a reasonable control for downloaded-and-executed code; I did not verify the manifest hashes against the upstream release.
  ```
  if not url.startswith("https://"):
          raise EngineUnavailable(f"Refusing to download FlexReg from {url}: only https is used.")
  ```
  Suggestion: Verify release_manifest.py hashes against the upstream SADT-VISOR commit before admission.

### FlexReg download-and-execute is pinned by commit and per-file sha256, and re-verified at import
info; safety; raised by deepseek
- **deepseek** (info, high confidence, quote partly verified) [`FlexRegRemote/FlexRegRemoteLib/verified_import.py:32`](https://github.com/DCBIA-OrthoLab/SlicerAutomatedDentalToolsRemote/blob/d4162bf462f69eea743baa58689930445d25bf96/FlexRegRemote/FlexRegRemoteLib/verified_import.py#L32): Positive finding, recorded because this is the riskiest construct in the extension (exec of downloaded code). The archive is fetched from a fixed https codeload URL by commit, size-capped, unpacked with path-containment and member/size ceilings, checked against release_manifest.py, and each module's bytes are re-hashed at the moment of import with the cache folder never on sys.path. This is materially stronger than the usual download-and-exec.
  ```
          with open(self.path, "rb") as handle:
              data = handle.read()
          if hashlib.sha256(data).hexdigest() != self.digest:
              raise ImportError(f"{module.__name__} is not the pinned release's file: refused")
          code = compile(data, self.path, "exec", dont_inherit=True)
  ```
  Suggestion: None required.

### Repository contains AI-agent instruction files under .claude/skills/
info; safety; raised by deepseek
- **deepseek** (info, low confidence, quote no quote) [`claude/skills/slicer-ui-design/SKILL.md:1`](https://github.com/DCBIA-OrthoLab/SlicerAutomatedDentalToolsRemote/blob/d4162bf462f69eea743baa58689930445d25bf96/claude/skills/slicer-ui-design/SKILL.md#L1): Three SKILL.md files (modernize-module-ui, slicer-panel-layout, slicer-ui-design) are instructions written for AI coding agents. They are not addressed to reviewers and I found no attempt to influence review, but I did not read them, so I cannot rule out content that would steer an AI assistant working in this repository.
  Suggestion: None required if the files are ordinary UI guidance; consider whether agent instructions belong in a distributed extension repository.

### SADT_VISOR_SOURCE environment variable bypasses hash verification
info; safety; raised by deepseek
- **deepseek** (info, high confidence, quote verified) [`FlexRegRemote/FlexRegRemoteLib/engine.py:317`](https://github.com/DCBIA-OrthoLab/SlicerAutomatedDentalToolsRemote/blob/d4162bf462f69eea743baa58689930445d25bf96/FlexRegRemote/FlexRegRemoteLib/engine.py#L317): When SADT_VISOR_SOURCE is set, the code executed in Slicer comes from that folder with release=None, i.e. no manifest check. This is a deliberate developer override and requires the user to set an environment variable, so it is not a hidden path, but it is an unverified exec path that a compromised environment could use.
  ```
      checkout = os.environ.get(SOURCE_VARIABLE, "")
      if checkout:
          folder = os.path.join(checkout, "tools", TOOL, "src")
          if os.path.isfile(os.path.join(folder, "sadt_flexreg", "__init__.py")):
              return folder, None
  ```
  Suggestion: Log a visible warning when the developer checkout is used, so a user who did not set the variable themselves notices.

### Unshipped VFACE_utils still pip-installs pandas and openpyxl
info; environment; raised by deepseek
- **deepseek** (info, high confidence, quote verified) [`VFACERemote/VFACERemote_utils/functionaq3dc.py:49`](https://github.com/DCBIA-OrthoLab/SlicerAutomatedDentalToolsRemote/blob/d4162bf462f69eea743baa58689930445d25bf96/VFACERemote/VFACERemote_utils/functionaq3dc.py#L49): VFACERemote/CMakeLists.txt ships only VFACERemote.py, so this dead code is not installed and cannot run. It is listed here so the pattern is not resurrected if VFACE_utils is ever re-added to MODULE_PYTHON_SCRIPTS.
  ```
          slicer.util.pip_install("pandas")
  ```
  Suggestion: Delete the dead VFACE_utils tree, as the CMakeLists comments say was done for ALI_Method and ASO_Method.

### Uploads are not de-identified; a one-time per-host warning is shown
info; safety; raised by deepseek
- **deepseek** (info, high confidence, quote verified) [`ServerToolsCore/ServerToolsCoreLib/settings_qt.py:122`](https://github.com/DCBIA-OrthoLab/SlicerAutomatedDentalToolsRemote/blob/d4162bf462f69eea743baa58689930445d25bf96/ServerToolsCore/ServerToolsCoreLib/settings_qt.py#L122): Medical images and DICOM headers leave the machine by design. The disclosure is explicit and fires once per server host before anything is sent, and the default SERVER_URL is https://set-your-server.invalid so nothing is transmitted until the user configures a server. The residual gap is that the notice is a dismissible warning rather than a per-run confirmation, and it is suppressed entirely for loopback hosts.
  ```
          slicer.util.warningDisplay(plain_text(_(
              "Files are uploaded unmodified.\n\n"
              "This client does not de-identify anything. What you select is sent to "
              "{0} as it sits on disk: the file names, the DICOM headers, and whatever "
              "identifiers they carry.\n\n"
  ```
  Suggestion: Consider a per-run confirmation (or a persistent banner in the panel) for the first upload of each session to a non-loopback host.


## Reviewer summaries

### DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`): needs fixes
Well-engineered client with genuinely careful security work (https-only, certifi-pinned TLS, no redirects, hash-verified download-and-execute for FlexReg, zip-bomb ceilings, an explicit "nothing is de-identified" notice). But it ships `slicer.util.pip_install` calls that violate the index's environment rules: AgentRemote pins `numpy<2` (a package Slicer bundles) and installs `sentence-transformers`, which pulls torch from PyPI outside PyTorchUtils; Medical_Data_Anonymizer installs unpinned `pandas`. Dead-but-present code (MRI2CBCTRemote, AREG_Method, VFACE_utils) contains the exact forbidden `torch==2.2.0 --index-url` pattern. License and SlicerCloud's deploy path were not inspected.
Not checked: LICENSE.txt and CITATION.cff — not read, so distribution permission for the extension and for the SADT-VISOR code it downloads is unverified; SlicerCloud/SlicerCloudLib/deploy.py (34 KB) and SlicerCloud/SlicerCloud.py — the docker/pkexec deployment path was not inspected; test_panel.py references a NoPkexec class, suggesting privilege escalation is involved; SlicerCloud/Testing/reset-docker-for-testing.sh (13 KB) — a destructive shell script in the repo, not read; ServerToolsCore/ServerToolsCoreLib/client.py, transfer.py, base_widget.py, formgen.py, slicer_io.py, digest.py, worker.py — the HTTP client, chunked transfer, archive extraction and form generation were not read line by line; Medical_Data_Anonymizer_ModuleRemote.py — I did not read the function containing the pip_install calls, so I cannot say whether they run at import or only on a button press; MRI2CBCTRemote.py, AREGRemote.py, VFACERemote.py, AgentRemote.py in full — only the regions around the search hits were read; The three .claude/skills/*/SKILL.md files — not read; README.md, ARCHITECTURE.md, DEIDENTIFICATION_SPEC.md, SECURITY.md — not read beyond what the file listing shows; Whether the referenced commit d4162bf462f69eea743baa58689930445d25bf96 exists and matches the catalog's scm_revision "main" — no network access; Actual build and CI results for the extension (the .github/workflows/*.yml files were not read and no CI report was available); Whether the SADT-VISOR release 2026.12.02-2 / commit 0a5d730c... and the sha256 values in release_manifest.py are genuine — no network access
Questions for the author: AgentRemote's CheckDependencies installs `numpy<2` and `sentence-transformers` into Slicer's shared interpreter. Can this be replaced by the Slicer PyTorch extension (PyTorchUtils) plus a numpy-compatible dependency set, so no Slicer-bundled package is pinned or downgraded?; Medical_Data_Anonymizer_ModuleRemote installs nine unpinned packages including pandas. Is this at import time or behind a button, and can it move to a separate environment?; The unbuilt MRI2CBCTRemote/MRI2CBCT_CLIRemote, AREGRemote/AREGRemote_Method and VFACERemote/VFACE_utils trees still contain the forbidden `torch==2.2.0 --index-url` and `pip_install('pandas')` patterns. Can they be deleted rather than kept in the shipped source?; What license covers the extension, and does it permit redistribution of the SADT-VISOR FlexReg code that FlexRegRemote downloads and executes?

### Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`): no concerns
AutomatedDentalToolsRemote is a well-structured extension that acts as a remote cloud client for dental analysis tools. All active modules correctly utilize CMake and Slicer scripted module conventions. Legacy modules with environment side-effects (such as MRI2CBCTRemote) are excluded from the build. The codebase includes thorough unit testing and clean UI/logic separation. 🟢 Recommend merge.
Not checked: Full runtime testing inside a real Slicer installation; Network calls to remote server endpoints

### Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`): needs fixes
Reviewed the catalog entry (tier 1, scm_revision "main", no build dependencies) and a sample of source: top-level CMakeLists, ALIRemote, FlexRegRemoteLib engine/verified_import, ServerToolsCore config, Medical_Data_Anonymizer install_dependencies, AgentRemote CheckDependencies, LICENSE.txt header. Main concerns: the entry pins a moving branch ("main") rather than a commit, so the reviewed code is not fixed; several modules call slicer.util.pip_install into Slicer's shared interpreter, one on a button press without a stated opt-in gate. Not verified: the full tree at any revision, whether the license grants redistribution to the extension's own content, and runtime behavior. Recommendation: needs fixes before admission, not a safety block on what I read.
Not checked: Most of the repository was not read: remaining module source (ASO, AREG, VISU, SlicerCloud, ServerToolsCore client, TLS, uploads), the full FlexReg engine and manifest hashes, and the remainder of the anonymizer and agent modules.; Whether the remote server receives patient data only after explicit user action, and what data is sent.; The exact revision d4162bf was not resolved or fetched; I reviewed the snapshot provided.; Full license grant for bundled or downloaded third-party code.; CI or build results; I could not run anything.
Questions for the author: Why is scm_revision 'main' rather than a pinned commit or tag?; Does the anonymizer's pip installs need to run in Slicer's shared interpreter, and can they be isolated?; Is MRI2CBCTRemote.py's torch install code still reachable in any shipped build?

