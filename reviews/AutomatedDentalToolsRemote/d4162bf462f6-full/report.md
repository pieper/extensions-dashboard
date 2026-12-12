# AI review: AutomatedDentalToolsRemote

> **AI-generated review, not yet checked by a maintainer.** Several AI models (listed below) read this extension's source as text; nothing was run. Findings can be wrong. Quotes were checked automatically against the source; anything marked *unverified* may be invented. A Slicer maintainer's verdict, when there is one, is shown on the dashboard.

- Source: https://github.com/DCBIA-OrthoLab/SlicerAutomatedDentalToolsRemote.git at commit `d4162bf462f69eea743baa58689930445d25bf96`
- Context: Extensions Index catalog entry
- Panel: full (Claude Sonnet 5.5 (`anthropic/claude-sonnet-5.5`), GPT-6.1 Terra (`openai/gpt-6.1-terra`), Gemini 4 Argon (`google/gemini-4-argon`))
- Reviewed 2026-12-11T04:51:09Z; cost $2.45
- Reviewers that did not finish: claude: HTTP 400: {"error":{"message":"Provider returned error","code":400,"metadata":{"raw":"{\"type\":\"error\",\"error\":{\"type\":\"invalid_request_error\",\"message\":\"tool_choice: type \\\"tool\\\" and \\\"any\\\" are not supported for this model.\"},\"request_id\":\"req_vrtx_011ChuLNwNJq9Q4BrTYUhCCn\"}","provider_name":"Google","is_byok":false,"previous_errors":[{"code":400,"message":"Provider ret

## Overall

| Criterion | gemini | gpt |
|---|---|---|
| safety | ok | blocking |
| environment | blocking | blocking |
| packaging | ok | unknown |
| license | ok | unknown |
| soundness | minor | concern |
| utility | ok | concern |
| **overall** | needs fixes | needs fixes |

## What each reviewer says the extension does

- **gemini**: AutomatedDentalToolsRemote is a 3D Slicer extension for dental and craniofacial image analysis (CBCT and intraoral scans) that acts as a thin client over a remote inference server for segmentation, landmark identification, orientation, and registration. It also includes local helper modules for cohort visualization/review (VISU), text de-identification (Medical Data Anonymizer), server deployment (SlicerCloud), and an LLM-assisted tool router (AgentRemote).
- **gpt**: Provides Slicer users with dental imaging tools, mostly by sending selected scans to a configurable remote inference server. It also includes local review, document anonymization, and AI-assistant modules.

## Disagreements (start here)

### D1. Anonymized output retains identifying filenames and mapping in the shared folder
single; category safety; raised by gpt; outcome after cross-examination: **real, major (2 of 2)**
- **gpt** (blocking, high confidence, quote verified, other lines) [`Medical_Data_Anonymizer_ModuleRemote/Medical_Data_Anonymizer_ModuleRemote.py:540`](https://github.com/DCBIA-OrthoLab/SlicerAutomatedDentalToolsRemote/blob/d4162bf462f69eea743baa58689930445d25bf96/Medical_Data_Anonymizer_ModuleRemote/Medical_Data_Anonymizer_ModuleRemote.py#L540): A file named with a patient's name or identifier retains it in the supposedly anonymized output filename. Lines 649–672 also write original filenames into file_mappings.csv in the same output folder; sharing that folder for the documented data-sharing use can disclose identifiers even if text redaction succeeds.
  ```
                  elif file_ext == ".txt":
                      new_file_name = file.replace(".txt", "_anonymized.txt")
                      output_path = os.path.join(output_folder, new_file_name)
                      with open(output_path, 'w', encoding='utf-8') as f:
                          f.write(anonymized_text)
  ```
  Suggestion: Use generated identifiers for output filenames and keep any identifying mapping in a separate, explicitly selected private location with a clear warning.
- gpt on re-check: **real: yes, blocking**: Medical_Data_Anonymizer_ModuleRemote/Medical_Data_Anonymizer_ModuleRemote.py:614-618 says `new_file_name = file.replace(".txt", "_anonymized.txt")` and writes that name. Lines 498-500 set `csv_file_path = os.path.join(output_folder, "file_mappings.csv")`; lines 649-652 record `"Original File Name": file` and lines 668-672 save the mapping there. README.md:684-685 recommends `Remove PHI from clinical notes and research documents` and `Prepare medical documents for sharing with external collaborators`. Sharing the output can disclose identifiers in both names and mapping; the README does disclose the mapping exists, but does not make it safe to share.
- gemini on re-check: **real: yes, major**: Medical_Data_Anonymizer_ModuleRemote/Medical_Data_Anonymizer_ModuleRemote.py lines 610-653 keep the original filename prefix (`new_file_name = file.replace(".txt", "_anonymized.txt")`, etc.) and lines 649-672 write `file_mappings.csv` containing `Original File Name` into the same `output_folder`. However, under the review policy ("Do not label ordinary bugs as safety issues merely because the extension processes medical images" unless there is a concrete path to harm, and noting this is a local utility writing to a user-selected directory and explicitly telling the user in a popup dialog at lines 676-680 that mappings were saved to `csv_file_path`), this is a design/soundness flaw (`major`), not a blocking admission defect.

### D2. Checkpoint unpacking recursively removes an existing output directory
single; category safety; raised by gpt; outcome after cross-examination: **real, minor (2 of 2)**
- **gpt** (blocking, high confidence, quote verified) [`ServerToolsCore/ServerToolsCoreLib/base_widget.py:2984`](https://github.com/DCBIA-OrthoLab/SlicerAutomatedDentalToolsRemote/blob/d4162bf462f69eea743baa58689930445d25bf96/ServerToolsCore/ServerToolsCoreLib/base_widget.py#L2984): The checkpoint path is predictable from the selected output directory, run number and step; run numbers restart with the widget. Reusing an output directory or returning to a checkpoint can erase prior review corrections or unrelated files at that path before the replacement archive is even validated.
  ```
          folder = os.path.join(run.output_dir, _CHECKPOINT_DIRNAME,
                                self._checkpointFolderName(run, checkpoint))
          shutil.rmtree(folder, ignore_errors=True)
          os.makedirs(folder, exist_ok=True)
          slicer_io.unzip_folder(checkpoint.path, folder)
          os.remove(checkpoint.path)
  ```
  Suggestion: Allocate a unique owned checkpoint directory per run and stage and validate replacements before any explicit, confirmed cleanup.
- gpt on re-check: **real: yes, blocking**: ServerToolsCore/ServerToolsCoreLib/base_widget.py:2922-2931 derives the folder from batch or run number and stopped step, and lines 2984-2988 execute `shutil.rmtree(folder, ignore_errors=True)` before `slicer_io.unzip_folder(checkpoint.path, folder)`. Lines 508 and 2119-2123 show the counter starts at zero per widget and increments. Reuse or revisiting a step can irreversibly delete an existing checkpoint tree, even if the new archive is invalid; whether a particular previous correction has already been sent back depends on the workflow.
- gemini on re-check: **real: yes, minor**: ServerToolsCore/ServerToolsCoreLib/base_widget.py lines 2984-2989 construct `folder = os.path.join(run.output_dir, _CHECKPOINT_DIRNAME, self._checkpointFolderName(run, checkpoint))` and call `shutil.rmtree(folder, ignore_errors=True)` before `slicer_io.unzip_folder(checkpoint.path, folder)`. Because `_CHECKPOINT_DIRNAME` is specifically `"quality_control"` (line 60) and `_checkpointFolderName` scopes it to `run_NN/<step>` or `batch_NN/<step>` (lines 2925-2931, where `step` is sanitized with `re.sub(r"[^A-Za-z0-9_.-]+", "_", name).strip("_")` and falls back to `"checkpoint"`), `rmtree` only ever clears a dedicated checkpoint staging subdirectory inside `quality_control/`, never arbitrary user directories. Re-unpacking a checkpoint when rewinding or re-running in the same output folder is intentional staging cleanup (documented at lines 2949-2952), so it is at most `minor`.

### D3. Cohort merge deletes pre-existing batch directories and colliding files
single; category safety; raised by gpt; outcome after cross-examination: **real, minor (2 of 2)**
- **gpt** (blocking, high confidence, quote verified) [`ServerToolsCore/ServerToolsCoreLib/base_widget.py:2615`](https://github.com/DCBIA-OrthoLab/SlicerAutomatedDentalToolsRemote/blob/d4162bf462f69eea743baa58689930445d25bf96/ServerToolsCore/ServerToolsCoreLib/base_widget.py#L2615): When a batched cohort finishes in a chosen output folder, every matching batch directory is merged and deleted, not just directories created by that run. _hoist leaves colliding source files behind (lines 2653–2658), so rmtree then deletes them, including pre-existing user files or results from another run.
  ```
          for name in names:
              folder = os.path.join(root, name)
              if not _BATCH_DIRNAME.match(name) or not os.path.isdir(folder):
                  continue
              try:
                  folded += self._hoist(folder, root)
  ```
  Suggestion: Use uniquely created per-run staging directories, merge only owned paths, and retain or explicitly resolve collisions without deleting either file.
- gpt on re-check: **real: yes, blocking**: ServerToolsCore/ServerToolsCoreLib/base_widget.py:2095-2113 uses the chosen root and creates batch directories with `exist_ok=True`. Lines 2615-2621 loop over every matching directory and execute `_hoist(folder, root)` followed by `shutil.rmtree(folder, ignore_errors=True)`. Lines 2656-2658 say `if os.path.exists(landing):` then `continue`, leaving the colliding source for deletion. On completion of a batched cohort, pre-existing batch files or colliding results can be lost.
- gemini on re-check: **real: yes, minor**: ServerToolsCore/ServerToolsCoreLib/base_widget.py lines 2615-2621 iterate over directories matching `_BATCH_DIRNAME` (`batch_NN`) in `root`, call `self._hoist(folder, root)`, and then `shutil.rmtree(folder, ignore_errors=True)`. In `_hoist` (lines 2656-2658), if `os.path.exists(landing)` is true, the file in `batch_NN` is skipped and subsequently removed when `batch_NN` is deleted. This is confined to `batch_NN` subdirectories in the user's chosen output folder when a batched cohort finishes and is documented behavior for merging batch subdirectories (lines 2595-2608, 2640-2647). It is a `minor` edge case if a user reuses a non-empty output directory with pre-existing `batch_NN` folders or colliding output filenames, not a blocking safety issue.

### D4. Failed anonymization writes original patient text as a successful result
single; category safety; raised by gpt; outcome after cross-examination: **real, major (2 of 2)**
- **gpt** (blocking, high confidence, quote verified) [`Medical_Data_Anonymizer_ModuleRemote/Medical_Data_Anonymizer_ModuleRemote.py:747`](https://github.com/DCBIA-OrthoLab/SlicerAutomatedDentalToolsRemote/blob/d4162bf462f69eea743baa58689930445d25bf96/Medical_Data_Anonymizer_ModuleRemote/Medical_Data_Anonymizer_ModuleRemote.py#L747): If analysis or anonymization raises, the original text is returned to the normal output-writing path (lines 594–618), which names the file anonymized and later reports success. A user sharing that output can disclose all original PHI without a visible failure.
  ```
              return anonymized.text
  
          except Exception as e:
              logger.error(f"Error in Presidio anonymization: {e}")
              return text  # Return original text if anonymization fails
  ```
  Suggestion: Fail closed: propagate the error, do not write an anonymized output for that input, and clearly report failed files in the completion dialog.
- gpt on re-check: **real: yes, blocking**: Medical_Data_Anonymizer_ModuleRemote/Medical_Data_Anonymizer_ModuleRemote.py:749-751 logs the exception and executes `return text  # Return original text if anonymization fails`. Lines 594-618 pass that value to the normal anonymized output path, and lines 673-679 report `Successfully processed`. Analysis or anonymization failure therefore can produce original PHI in a supposedly anonymized file without an error dialog; the error is logged.
- gemini on re-check: **real: yes, major**: Medical_Data_Anonymizer_ModuleRemote/Medical_Data_Anonymizer_ModuleRemote.py lines 749-751 catch `Exception` in `anonymize_text_presidio`, log an error, and `return text` (the unredacted original text). Callers at lines 594-655 then write `anonymized_text` to `<name>_anonymized.<ext>` and record it as processed without surfacing the error in the UI dialog (lines 676-680). Silently writing unredacted text into a file labeled `_anonymized` on exception is a real defect (`major`), though since the module runs locally on user files without transmitting data externally, it should be classified as a major bug rather than a blocking security vulnerability.

### D5. Result archives overwrite existing files in the selected output directory
single; category safety; raised by gpt; outcome after cross-examination: **real, info (2 of 2)**
- **gpt** (blocking, high confidence, quote verified) [`ServerToolsCore/ServerToolsCoreLib/slicer_io.py:303`](https://github.com/DCBIA-OrthoLab/SlicerAutomatedDentalToolsRemote/blob/d4162bf462f69eea743baa58689930445d25bf96/ServerToolsCore/ServerToolsCoreLib/slicer_io.py#L303): Server result archives are extracted into the chosen result directory, which may already contain earlier work. Path containment checks do not check for existing filenames, so Python's extraction overwrites matching user files without confirmation.
  ```
      os.makedirs(dest_dir, exist_ok=True)
      root = os.path.realpath(dest_dir)
      with zipfile.ZipFile(zip_path, "r") as archive:
          members = archive.infolist()
          _check_archive(members, root)
          written = []
  ```
  Suggestion: Extract to a unique staging folder and refuse or ask about each destination collision before committing results.
- gpt on re-check: **real: yes, blocking**: ServerToolsCore/ServerToolsCoreLib/base_widget.py:2513-2518 calls `slicer_io.unzip_folder(result.path, os.path.dirname(result.path))`; lines 2095-2103 select the output directory. ServerToolsCore/ServerToolsCoreLib/slicer_io.py:303-310 validates members and then calls `archive.extract(member, root)` without a collision check; its checks at lines 328-344 concern unsafe paths. A result filename matching a pre-existing file is overwritten without confirmation. The default suggested folder reduces but does not eliminate this risk for explicitly chosen/reused directories.
- gemini on re-check: **real: yes, info**: ServerToolsCore/ServerToolsCoreLib/slicer_io.py lines 303-313 validate archive members against path traversal, symlinks, and size limits (`_check_archive`, lines 316-344), and then extract members into the user-selected destination directory (`archive.extract(member, root)`). Overwriting files with matching names inside the user-selected output folder when saving tool outputs is normal file-output behavior (and `base_widget.py` lines 2549-2558 even auto-increments the suggested default output folder between runs unless the user explicitly selects an existing folder). This is `info` / expected behavior, not a blocking safety issue.

### D6. Rating of safety
rating dispute; category safety; raised by gemini, gpt; outcome after cross-examination: **settled by the findings: concern (blocking, minor)**
Ratings: gemini ok, gpt blocking
- gpt on re-check: **rating blocking**: The inspected safety defects include the fail-open anonymizer (`Medical_Data_Anonymizer_ModuleRemote/Medical_Data_Anonymizer_ModuleRemote.py:749-751`: `return text  # Return original text if anonymization fails`) and destructive checkpoint cleanup (`ServerToolsCore/ServerToolsCoreLib/base_widget.py:2984-2988`: `shutil.rmtree(folder, ignore_errors=True)`). They provide concrete paths to PHI disclosure or data loss. This judgment is based on the cited paths, not an exhaustive audit or a verified source revision.
- gemini on re-check: **rating minor**: Archive extraction in `ServerToolsCore/ServerToolsCoreLib/slicer_io.py` (lines 316-345) carefully checks for path traversal, symlinks, and zip bombs, and checkpoint/batch directory operations in `base_widget.py` (lines 2615-2621, 2984-2990) are strictly confined to dedicated subdirectories (`quality_control/run_NN/<step>` and `batch_NN`). The issues in `Medical_Data_Anonymizer_ModuleRemote.py` (lines 610-653 keeping filenames/writing `file_mappings.csv` in the output folder, and lines 749-751 returning original text on Presidio exception) are local data-handling/anonymization bugs that warrant fixing (`minor`/`concern` overall, non-blocking under the Extensions Index admission policy), not malicious or blocking safety vulnerabilities.

### D7. Rating of utility
rating dispute; category utility; raised by gemini, gpt; outcome after cross-examination: **settled by the findings: ok (concern, ok)**
Ratings: gemini ok, gpt concern
- gpt on re-check: **rating concern**: README.md:282 directs users to download models with `the Download latest models button`, whereas AMASSSRemote/AMASSSRemote.py:71-75 says `the model is picked server-side, hence no` / `"Download latest models" button.` README.md:623 claims the anonymizer `helps ensure HIPAA compliance`, yet its failure path returns original text (Medical_Data_Anonymizer_ModuleRemote/Medical_Data_Anonymizer_ModuleRemote.py:749-751). These misleading instructions and privacy claims materially impair safe use. There are useful docs, sample data (README.md:295), and tests (ServerToolsCore/Testing/Python/test_unzip.py:44-59); I did not run them or assess external validation.
- gemini on re-check: **rating ok**: The extension provides a comprehensive suite of remote dental analysis modules built on `ServerToolsCore` (`base_widget.py`) with schema-driven UI, test file support, quality control checkpoint review, and cohort batching, alongside local utilities like `Medical_Data_Anonymizer_ModuleRemote`. While `Medical_Data_Anonymizer_ModuleRemote` has flaws in its error handling and filename anonymization, the overall utility of the extension is `ok` (or `minor`).


## Findings all reviewers agree on

### AgentRemote installs PyTorch via pip and pins/downgrades Slicer's bundled numpy
blocking; environment; raised by gemini, gpt
- **gemini** (blocking, high confidence, quote verified) [`AgentRemote/AgentRemote.py:961`](https://github.com/DCBIA-OrthoLab/SlicerAutomatedDentalToolsRemote/blob/d4162bf462f69eea743baa58689930445d25bf96/AgentRemote/AgentRemote.py#L961): When a user clicks the 'Check' button in AgentRemote, `CheckDependencies` calls `slicer.util.pip_install` on `numpy<2` and `sentence-transformers` (which pulls PyTorch directly from PyPI as a dependency rather than using Slicer's `PyTorchUtils` extension). Downgrading or pinning `numpy` in Slicer's shared Python environment and installing PyTorch directly from PyPI can break Slicer's bundled packages and other extensions.
  ```
          packages = [
              "ollama",
              "pyyaml",
              "transformers<4.53.0",
              "numpy<2",
              "sentence-transformers",
  ```
  Suggestion: Do not pin or downgrade Slicer's bundled `numpy` (`numpy<2`), and install PyTorch through Slicer's `PyTorchUtils` extension (`slicer_pytorch` in `build_dependencies` / `EXTENSION_DEPENDS`) before installing `sentence-transformers` (or install `sentence-transformers` with `--no-deps` if appropriate, or move the cross-encoder routing to the remote server).
- **gpt** (blocking, high confidence, quote verified) [`AgentRemote/AgentRemote.py:961`](https://github.com/DCBIA-OrthoLab/SlicerAutomatedDentalToolsRemote/blob/d4162bf462f69eea743baa58689930445d25bf96/AgentRemote/AgentRemote.py#L961): Using the Agent's Check button installs into Slicer's shared site-packages. The numpy<2 constraint can downgrade Slicer's bundled NumPy, and sentence-transformers pulls torch outside the Slicer PyTorch extension, potentially breaking Slicer and other extensions.
  ```
          packages = [
              "ollama",
              "pyyaml",
              "transformers<4.53.0",
              "numpy<2",
              "sentence-transformers",
  ```
  Suggestion: Use the PyTorch extension for torch, avoid changing Slicer-bundled NumPy, and isolate or otherwise ensure compatibility of remaining dependencies.

### Global suppression of all Python warnings at module import/Slicer startup
major; environment; raised by gemini, gpt
- **gemini** (major, high confidence, quote verified) [`Medical_Data_Anonymizer_ModuleRemote/Medical_Data_Anonymizer_ModuleRemote.py:24`](https://github.com/DCBIA-OrthoLab/SlicerAutomatedDentalToolsRemote/blob/d4162bf462f69eea743baa58689930445d25bf96/Medical_Data_Anonymizer_ModuleRemote/Medical_Data_Anonymizer_ModuleRemote.py#L24): `Medical_Data_Anonymizer_ModuleRemote.py` executes `warnings.filterwarnings('ignore')` at module top-level, which runs at Slicer startup when Slicer discovers scripted modules. This silences all Python warnings globally across the entire Slicer session for all modules and extensions, even for users who never open this module.
  ```
  # Suppress Presidio multilingual warnings - we only use English
  os.environ['PRESIDIO_SUPPRESS_WARNINGS'] = '1'
  
  # Suppress warnings before importing Presidio
  warnings.filterwarnings('ignore')
  ```
  Suggestion: Scope warning filters to specific warning categories or modules inside the functions where Presidio is actually imported/invoked (e.g., using `warnings.catch_warnings()`), rather than calling `warnings.filterwarnings('ignore')` globally at module import time.
- **gpt** (major, high confidence, quote verified) [`Medical_Data_Anonymizer_ModuleRemote/Medical_Data_Anonymizer_ModuleRemote.py:24`](https://github.com/DCBIA-OrthoLab/SlicerAutomatedDentalToolsRemote/blob/d4162bf462f69eea743baa58689930445d25bf96/Medical_Data_Anonymizer_ModuleRemote/Medical_Data_Anonymizer_ModuleRemote.py#L24): The module is built and discovered with the extension. Its top-level unqualified warning filter suppresses warnings from Slicer and unrelated extensions even when the user never opens the anonymizer.
  ```
  # Suppress Presidio multilingual warnings - we only use English
  os.environ['PRESIDIO_SUPPRESS_WARNINGS'] = '1'
  
  # Suppress warnings before importing Presidio
  warnings.filterwarnings('ignore')
  ```
  Suggestion: Remove the global filter, or use a narrow warnings.catch_warnings scope around the specific operation and warning category.


## Findings from some reviewers

### Duplicate landmark labels cause unrelated point positions to be rewritten
minor; soundness; raised by gpt
- **gpt** (minor, high confidence, quote verified) [`VISU/VISULib/edits.py:67`](https://github.com/DCBIA-OrthoLab/SlicerAutomatedDentalToolsRemote/blob/d4162bf462f69eea743baa58689930445d25bf96/VISU/VISULib/edits.py#L67): VISU builds the positions dictionary keyed by point label. If a markups file has repeated or empty labels, one point's position replaces another's in the dictionary and saving can move multiple points to the same position even when only one was edited.
  ```
      markups = (document.get("markups") or [{}])[0]
      moved = 0
      for point in markups.get("controlPoints") or []:
          wanted = positions.get(point.get("label", ""))
          if wanted is None:
              continue
  ```
  Suggestion: Use stable control-point IDs and reject or explicitly handle ambiguous labels before saving.

### Unconditional top-level import of unbundled `yaml` in Agent_CLIRemote_utils
minor; soundness; raised by gemini
- **gemini** (minor, high confidence, quote verified) [`Agent_CLIRemote/Agent_CLIRemote_utils/utils.py:6`](https://github.com/DCBIA-OrthoLab/SlicerAutomatedDentalToolsRemote/blob/d4162bf462f69eea743baa58689930445d25bf96/Agent_CLIRemote/Agent_CLIRemote_utils/utils.py#L6): `Agent_CLIRemote.py` imports `Agent_CLIRemote_utils.utils` at the top level, which immediately executes `import yaml`. Because `pyyaml` is not bundled by default in Slicer's Python environment (it is only installed when a user clicks 'Check' in `AgentRemote`), `Agent_CLIRemote` will fail to import/run until `AgentRemote.CheckDependencies` has been executed. Furthermore, `AgentRemote._proposeRepair` imports `Agent_CLIRemote_utils.utils` inside Slicer.
  ```
  from typing import Dict, Any, Tuple, List, Optional, TYPE_CHECKING
  import yaml
  ```
  Suggestion: Lazily import `yaml` inside `load_manifest()` or handle `ImportError` gracefully with a clear message.

### Unused legacy directories kept in repository tree
info; packaging; raised by gemini
- **gemini** (info, high confidence, quote verified) [`CMakeLists.txt:32`](https://github.com/DCBIA-OrthoLab/SlicerAutomatedDentalToolsRemote/blob/d4162bf462f69eea743baa58689930445d25bf96/CMakeLists.txt#L32): The repository keeps unbuilt/unwired legacy directories (`MRI2CBCTRemote`, `MRI2CBCT_CLIRemote`, `AREGRemote/AREGRemote_Method`, `VFACERemote/VFACERemote_utils`, `BATCHDENTALSEGRemote/Resources/ML`) in the git tree. While intentionally excluded from `CMakeLists.txt`, they add weight to the repository checkout.
  ```
  # MRI2CBCTRemote and MRI2CBCT_CLIRemote are kept in the tree but not built:
  # they stay out until MRI2CBCT is ported to the tool server.
  ```
  Suggestion: Consider removing unused legacy directories once migration to the server architecture is finalized.


## Reviewer summaries

### Gemini 4 Argon (`google/gemini-4-argon`): needs fixes
AutomatedDentalToolsRemote has an exemplary, security-conscious core architecture (`ServerToolsCore`, `VISU`, `FlexRegRemote`, `SlicerCloud`) with strict HTTPS/TLS enforcement, safe archive extraction, SHA-256 verified code loading, and explicit user warnings before transmitting data. However, one legacy module (`AgentRemote`) still installs `numpy<2` and `sentence-transformers` (which pulls `torch` from PyPI) into Slicer's Python environment via `pip_install`, and `Medical_Data_Anonymizer_ModuleRemote` globally silences all Python warnings at module import time.

🔴 Do not merge yet: `AgentRemote/AgentRemote.py` pins/downgrades Slicer's bundled `numpy` (`numpy<2`) and installs PyTorch from PyPI as a transitive dependency of `sentence-transformers` instead of using Slicer's `PyTorchUtils` extension.
Not checked: Logos.psd (2 MB binary file not available to read); Full contents of VFACERemote_utils, AREGRemote_Method, and MRI2CBCTRemote directories (verified via CMakeLists.txt that they are not built or installed); Remote server implementation in external repositories (DCBIA-OrthoLab/VISOR-serve and DCBIA-OrthoLab/SADT-VISOR)
Questions for the author: Can AgentRemote / Agent_CLIRemote be updated to avoid installing `numpy<2` and transitive PyPI `torch` (via `sentence-transformers`) into Slicer's shared Python environment?

### GPT-6.1 Terra (`openai/gpt-6.1-terra`): needs fixes
The remote client documents network transfer and checks TLS, but the document anonymizer can label unchanged PHI as anonymized. Result handling can also overwrite or delete existing files, and the agent installs PyTorch through pip while constraining Slicer's NumPy. These admission issues need fixes; the separately downloaded FlexReg code and its distribution terms also remain unverified. 🔴 Do not merge yet.
Not checked: The catalog's moving main branch was not resolved independently to the supplied commit; prior catalog entry and review baseline were unavailable.; No code was executed; no Slicer build, tests, runtime behavior, or CI results were verified.; The pinned SADT-VISOR FlexReg payload, server implementation, downloadable models, and their licenses were not accessible for independent inspection.; The full repository and binary assets were not exhaustively inspected.

