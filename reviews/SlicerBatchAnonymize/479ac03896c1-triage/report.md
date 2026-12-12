# AI review: SlicerBatchAnonymize

> **AI-generated review, not yet checked by a maintainer.** Several AI models (listed below) read this extension's source as text; nothing was run. Findings can be wrong. Quotes were checked automatically against the source; anything marked *unverified* may be invented. A Slicer maintainer's verdict, when there is one, is shown on the dashboard.

- Source: https://github.com/hina-shah/SlicerBatchAnonymize.git at commit `479ac03896c1732b3af6dee4865485bae770f8ec`
- Context: Extensions Index catalog entry
- Panel: triage (Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`), Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`), DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`))
- Reviewed 2026-12-06T01:21:37Z; cost $0.07

## Overall

| Criterion | deepseek | flash-lite | haiku |
|---|---|---|---|
| safety | blocking | ok | concern |
| environment | minor | ok | minor |
| packaging | ok | ok | ok |
| license | ok | ok | ok |
| soundness | concern | ok | concern |
| utility | concern | ok | concern |
| **overall** | needs fixes | no concerns | needs fixes |

## What each reviewer says the extension does

- **deepseek**: SlicerBatchAnonymize is a scripted Slicer module (category DSCI) that batch-imports DICOM series from a chosen directory into Slicer's DICOM database and re-exports them under new names/UIDs as NIfTI, GIPL, NRRD or DICOM, writing a crosswalk CSV. It targets researchers who need to de-identify imaging datasets before sharing.
- **flash-lite**: SlicerBatchAnonymize is a Slicer extension that provides a user-friendly interface to batch anonymize DICOM images and export them in various formats (such as NIfTI or anonymized DICOM series) with a crosswalk mapping file.
- **haiku**: SlicerBatchAnonymize is a scripted Slicer module that batch-imports DICOM series into Slicer's DICOM database, re-exports them with replaced identifiers (UUID or prefix-based names, optional age/sex retention), and writes a crosswalk CSV mapping original paths to anonymized names. It is aimed at researchers who need to de-identify imaging data before sharing.

## Disagreements (start here)

### D1. DICOM export leaves most identifying tags intact (PatientName, AccessionNumber, InstitutionName, private tags)
partial; category safety; raised by deepseek, haiku; outcome after cross-examination: **not re-checked**
- **deepseek** (blocking, high confidence, quote verified) [`SlicerBatchAnonymize/SlicerBatchAnonymize.py:573`](https://github.com/hina-shah/SlicerBatchAnonymize/blob/479ac03896c1732b3af6dee4865485bae770f8ec/SlicerBatchAnonymize/SlicerBatchAnonymize.py#L573): The module advertises anonymization, but the only tags replaced are PatientID, Study/SeriesInstanceUID, StudyTime, ContentDate/Time and StudyDate. PatientName, PatientBirthDate (unless 'Keep ages' is checked), AccessionNumber, InstitutionName, ReferringPhysicianName, device/serial tags and all private tags are copied from the source series into the exported DICOM. A user who trusts the tool and shares the .dcm output would distribute directly identifying data, which is a concrete path to a privacy breach. The non-DICOM outputs (NIfTI/GIPL/NRRD) are also written from a volume loaded via DICOMScalarVolumePlugin, which does not strip metadata from the source headers.
  ```
  for exp in exportables:
                        exp.directory = output_folder
                        exp.setTag("PatientID", patientid_ded)
                        exp.setTag("StudyInstanceUID", studyid_ded)
                        exp.setTag("SeriesInstanceUID", series_ded)
  ```
  Suggestion: Clear or replace the full set of identifying tags (PatientName, PatientBirthDate, AccessionNumber, InstitutionName, ReferringPhysicianName, StudyID, private tags) before export, ideally by using Slicer's DICOM anonymization/export filters, and document exactly which tags are removed.
- **haiku** (major, medium confidence, quote verified) [`SlicerBatchAnonymize/SlicerBatchAnonymize.py:575`](https://github.com/hina-shah/SlicerBatchAnonymize/blob/479ac03896c1732b3af6dee4865485bae770f8ec/SlicerBatchAnonymize/SlicerBatchAnonymize.py#L575): For .dcm output only a fixed list of tags is set (PatientID, StudyDate, times, and optionally age/sex). PatientName, institution, accession number, referring physician and similar tags are never explicitly cleared, and the code does not check the output afterwards. Whether the Slicer DICOMScalarVolume exporter copies such tags from the source is not verifiable from the repository. If it does, identifiers would leak into shared outputs while the user believes the data is anonymized.
  ```
  exp.setTag("PatientID", patientid_ded)
                        exp.setTag("StudyInstanceUID", studyid_ded)
                        exp.setTag("SeriesInstanceUID", series_ded)
                        exp.setTag("StudyTime", "")
  ```
  Suggestion: Document exactly which tags are removed, add an explicit PatientName and other-identifier blank list or a whitelist, and add a post-export check that re-reads the output and flags residual PHI. Test on a sample with known identifiers.

### D2. Module changes persistent global Slicer UI settings and is not restored on exit
single; category environment; raised by haiku; outcome after cross-examination: **not re-checked**
- **haiku** (major, high confidence, quote verified) [`SlicerBatchAnonymize/SlicerBatchAnonymize.py:199`](https://github.com/hina-shah/SlicerBatchAnonymize/blob/479ac03896c1732b3af6dee4865485bae770f8ec/SlicerBatchAnonymize/SlicerBatchAnonymize.py#L199): Opening the module hides menus, toolbars, data probe, and the logo, writes QSettings 'MainWindow/RestoreGeometry'=false, and changes the window title and layout. These persist beyond this module and affect users who never use it. The Ctrl+Shift+b shortcut is also added without cleanup.
  ```
  if singleModule:
            # We hide all toolbars, etc. which is inconvenient as a default startup setting,
            # therefore disable saving of window setup.
            settings = qt.QSettings()
            settings.setValue('MainWindow/RestoreGeometry', 'false')
  ```
  Suggestion: Restore prior UI state in exit() and cleanup(), or drop the single-module mode. Do not persist QSettings changes.

### D3. Stale birth date from a previous series can be written into anonymized output
partial; category soundness; raised by deepseek, haiku; outcome after cross-examination: **not re-checked**
- **deepseek** (major, high confidence, quote partly verified) [`SlicerBatchAnonymize/SlicerBatchAnonymize.py:536`](https://github.com/hina-shah/SlicerBatchAnonymize/blob/479ac03896c1732b3af6dee4865485bae770f8ec/SlicerBatchAnonymize/SlicerBatchAnonymize.py#L536): dob_dt is only assigned when PatientBirthDate is non-empty, but line 585 uses dob_dt.strftime(...) whenever 'Keep ages' is checked, raising NameError for series without a birth date. In the exception handler, image_node may never have been assigned (e.g. examineForImport/load raised), so 'if image_node is not None' raises UnboundLocalError, which escapes the inner try and aborts the whole batch via the outer handler at line 609.
  ```
  if dob!="":
                    dob_dt = datetime.strptime(dob, '%Y%m%d')
  ...
                    if image_node is not None:
  ```
  Suggestion: Initialize image_node = None and dob_dt = None before the try block and guard the keep_age branch on dob_dt being set.
- **haiku** (major, high confidence, quote verified) [`SlicerBatchAnonymize/SlicerBatchAnonymize.py:534`](https://github.com/hina-shah/SlicerBatchAnonymize/blob/479ac03896c1732b3af6dee4865485bae770f8ec/SlicerBatchAnonymize/SlicerBatchAnonymize.py#L534): dob_dt is only assigned when the series has a non-empty DOB (lines 535-537). When keep_age is True, line 585 uses dob_dt unconditionally. If the current series has no birth date, the value from the previous series, possibly another patient, is written as PatientBirthDate. On the first iteration it raises NameError, which the inner except turns into a failed file. This leaks cross-patient metadata and corrupts output.
  ```
  dob = slicerdb.fileValue(files[0], "0010,0030")
                  if dob!="":
                    dob_dt = datetime.strptime(dob, '%Y%m%d')
                    dob_dt = dob_dt + timedelta(days=random_offset)
  ```
  Suggestion: Set dob_dt = None before the check, and only emit PatientBirthDate when it is not None. Reset per series.

### D4. Subject hierarchy singleton node is removed from the scene
single; category soundness; raised by deepseek; outcome after cross-examination: **not re-checked**
- **deepseek** (major, high confidence, quote partly verified) [`SlicerBatchAnonymize/SlicerBatchAnonymize.py:562`](https://github.com/hina-shah/SlicerBatchAnonymize/blob/479ac03896c1732b3af6dee4865485bae770f8ec/SlicerBatchAnonymize/SlicerBatchAnonymize.py#L562): shNode is the scene-wide subject hierarchy node, not a node created for this series. Removing it deletes the subject hierarchy for the whole scene, breaking the Data module, other modules that rely on subject hierarchy, and any loaded data. This happens on every DICOM export iteration.
  ```
  shNode = slicer.vtkMRMLSubjectHierarchyNode.GetSubjectHierarchyNode(slicer.mrmlScene)
  ...
                      slicer.mrmlScene.RemoveNode(shNode)
  ```
  Suggestion: Do not remove the subject hierarchy node; instead remove only the created subject/study items (shNode.RemoveItem(patientItemID)) or the volume node.

### D5. crosswalk.csv with original input paths is written into the same output folder as the anonymized data
partial; category safety; raised by deepseek, haiku; outcome after cross-examination: **not re-checked**
- **deepseek** (major, high confidence, quote verified) [`SlicerBatchAnonymize/SlicerBatchAnonymize.py:616`](https://github.com/hina-shah/SlicerBatchAnonymize/blob/479ac03896c1732b3af6dee4865485bae770f8ec/SlicerBatchAnonymize/SlicerBatchAnonymize.py#L616): crosswalk entries are built as {"input": imgpath, "output": out_path} (line 607), where imgpath is the original directory path of the source series. The file is written into output_dir, the folder the user is told contains the anonymized data. Anyone who receives that folder gets a mapping from anonymized filenames back to the original (often patient-identifying) directory names, defeating the anonymization. details.csv (lines 625-630) similarly stores StudyDate/PatientBirthDate/Gender next to the output.
  ```
  with open(output_dir/"crosswalk.csv", "w", encoding="utf-8") as f:
            w = csv.DictWriter(f, crosswalk[0].keys())
  ```
  Suggestion: Write the crosswalk/details files to a separate user-chosen location, warn the user that they contain identifying information, and exclude them from the anonymized output folder by default.
- **haiku** (minor, medium confidence, quote partly verified) [`SlicerBatchAnonymize/SlicerBatchAnonymize.py:607`](https://github.com/hina-shah/SlicerBatchAnonymize/blob/479ac03896c1732b3af6dee4865485bae770f8ec/SlicerBatchAnonymize/SlicerBatchAnonymize.py#L607): crosswalk.csv stores the original input directory path, which often contains patient names or MRNs, next to the anonymized files. details.csv records birth dates and ages per output ID. If the output folder is shared with the de-identified data, re-identification becomes straightforward. This may be intended (the README mentions a mapping file), but the file should be kept separate and this risk should be stated to users.
  ```
  crosswalk.append( {"input": imgpath, "output" : out_path})
  ...
  with open(output_dir/"crosswalk.csv", "w", encoding="utf-8") as f:
  ```
  Suggestion: Warn the user in the UI that the crosswalk is re-identifying. Consider writing it outside the shared output folder or encrypting it. Do not silently overwrite existing crosswalk.csv or details.csv.

### D6. Rating of safety
rating dispute; category safety; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by the findings: ok (blocking, ok, concern)**
Ratings: deepseek blocking, flash-lite ok, haiku concern

### D7. Rating of soundness
rating dispute; category soundness; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by majority: concern (2 of 3)**
Ratings: deepseek concern, flash-lite ok, haiku concern

### D8. Rating of utility
rating dispute; category utility; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by majority: concern (2 of 3)**
Ratings: deepseek concern, flash-lite ok, haiku concern


## Findings from some reviewers

### DICOM tag lookup uses a malformed key with a space
minor; soundness; raised by deepseek, haiku
- **deepseek** (minor, medium confidence, quote verified) [`SlicerBatchAnonymize/SlicerBatchAnonymize.py:532`](https://github.com/hina-shah/SlicerBatchAnonymize/blob/479ac03896c1732b3af6dee4865485bae770f8ec/SlicerBatchAnonymize/SlicerBatchAnonymize.py#L532): The PatientAge lookup uses "0010, 1010" with a space after the comma, which does not match the expected 'gggg,eeee' form, so the existing age is likely never read and the computed age path is always taken (or the value comes back empty).
  ```
  gender = slicerdb.fileValue(files[0], "0010,0040")
                agestr = slicerdb.fileValue(files[0], "0010, 1010")
  ```
  Suggestion: Use "0010,1010".
- **haiku** (minor, medium confidence, quote verified) [`SlicerBatchAnonymize/SlicerBatchAnonymize.py:533`](https://github.com/hina-shah/SlicerBatchAnonymize/blob/479ac03896c1732b3af6dee4865485bae770f8ec/SlicerBatchAnonymize/SlicerBatchAnonymize.py#L533): The PatientAge tag is looked up as "0010, 1010" with a space. The lookup likely returns empty, so agestr is always recomputed from DOB and study date. Recorded ages may be wrong or inconsistent with the source DICOM.
  ```
  agestr = slicerdb.fileValue(files[0], "0010, 1010")
  ```
  Suggestion: Use "0010,1010".

### Dead or stale variable in exception path and an unhandled empty-series case abort the whole batch
minor; soundness; raised by haiku
- **haiku** (minor, medium confidence, quote verified, other lines) [`SlicerBatchAnonymize/SlicerBatchAnonymize.py:377`](https://github.com/hina-shah/SlicerBatchAnonymize/blob/479ac03896c1732b3af6dee4865485bae770f8ec/SlicerBatchAnonymize/SlicerBatchAnonymize.py#L377): If examineForImport raises before image_node is assigned, the except block refers to a stale or unbound image_node. An empty series (files[0] on an empty list) raises IndexError at the outer level, which aborts all remaining patients with only a log message and no UI error.
  ```
  except Exception as e:
                    logging.error("Error reading/writing file: {}\n{}".format(imgpath,e))
                    if image_node is not None:
                      slicer.mrmlScene.RemoveNode(image_node)
  ```
  Suggestion: Initialize image_node = None at the top of each iteration. Skip empty series explicitly. Report aborts to the user with errorDisplay rather than only logging them.

### Existing output files are silently overwritten
minor; safety; raised by deepseek
- **deepseek** (minor, high confidence, quote verified, other lines) [`SlicerBatchAnonymize/SlicerBatchAnonymize.py:557`](https://github.com/hina-shah/SlicerBatchAnonymize/blob/479ac03896c1732b3af6dee4865485bae770f8ec/SlicerBatchAnonymize/SlicerBatchAnonymize.py#L557): Output names come from a user-editable prefix/UUID or manual table edits; if the user points the output directory at a folder that already contains files with those names (or re-runs the module), the files are overwritten without any confirmation. crosswalk.csv, details.csv and files_not_converted.txt are likewise overwritten unconditionally.
  ```
  filename = input_image_list[imgpath][1] + out_format
                    out_path = output_dir / filename
                    slicer.util.saveNode(image_node, str(out_path))
  ```
  Suggestion: Check for existing files and ask the user before overwriting, or refuse to write into a non-empty directory.

### Long batch processing runs on the GUI thread with a cancel flag that is never cleared
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`SlicerBatchAnonymize/SlicerBatchAnonymize.py:492`](https://github.com/hina-shah/SlicerBatchAnonymize/blob/479ac03896c1732b3af6dee4865485bae770f8ec/SlicerBatchAnonymize/SlicerBatchAnonymize.py#L492): process() is called directly from onApplyButton (line 376) and only calls slicer.app.processEvents() between items; the progress dialog with an Abort button is commented out (lines 487-489, 511). self.process_cont is set True at the start of process() and never set False anywhere, so the cancel branches at lines 492 and 525 are dead code and the user cannot stop a long run.
  ```
  if self.process_cont == False:
            self.reportProgress("Process canceled", 0, progressbar, progressmsg)
            break
  ```
  Suggestion: Run the batch in a CLI node / worker thread with a real cancellable progress dialog, or wire the progress dialog's canceled signal to process_cont.

### Module setup mutates global application state and persists a settings change
minor; environment; raised by deepseek
- **deepseek** (minor, high confidence, quote partly verified) [`SlicerBatchAnonymize/SlicerBatchAnonymize.py:118`](https://github.com/hina-shah/SlicerBatchAnonymize/blob/479ac03896c1732b3af6dee4865485bae770f8ec/SlicerBatchAnonymize/SlicerBatchAnonymize.py#L118): Opening the module forces a one-up layout, renames the main window, hides toolbars/menu bars and writes QSettings 'MainWindow/RestoreGeometry'='false' (lines 202-203) without restoring it on exit, so the user's saved window setup is permanently altered even after leaving the module.
  ```
  mgr.setLayout(slicer.vtkMRMLLayoutNode.SlicerLayoutOneUpYellowSliceView)
  ...
      slicer.util.mainWindow().setWindowTitle("DSCI Anonymization tool")
  ```
  Suggestion: Do not change the main window title or persist settings; restore the previous layout/toolbar visibility in exit()/cleanup().

### Registered test is a no-op and there is no sample data or validation guidance
minor; utility; raised by deepseek, haiku
- **deepseek** (minor, high confidence, quote verified, other lines) [`SlicerBatchAnonymize/SlicerBatchAnonymize.py:88`](https://github.com/hina-shah/SlicerBatchAnonymize/blob/479ac03896c1732b3af6dee4865485bae770f8ec/SlicerBatchAnonymize/SlicerBatchAnonymize.py#L88): The only test calls process() with all-None arguments, which returns immediately at line 448-449, so it verifies nothing. For a de-identification tool there is no test data, no check that identifiers are removed, and no disclaimer in README about verifying outputs before sharing.
  ```
  logic = SlicerBatchAnonymizeLogic()
  
        # Test algorithm with non-inverted threshold
        logic.process(None, None, None, None, None)
  ```
  Suggestion: Add a test with a small synthetic DICOM series that asserts identifying tags are absent from the output, and add a disclaimer/validation note to the README.
- **haiku** (minor, high confidence, quote verified, other lines) [`SlicerBatchAnonymize/SlicerBatchAnonymize.py:88`](https://github.com/hina-shah/SlicerBatchAnonymize/blob/479ac03896c1732b3af6dee4865485bae770f8ec/SlicerBatchAnonymize/SlicerBatchAnonymize.py#L88): The only test calls logic.process with None arguments and asserts nothing. The Python test CMake registration is commented out. No sample data is provided, and nothing tells users that the output is not guaranteed de-identified (for example under HIPAA Safe Harbor). For a tool handling medical images, this is a real usability and safety gap.
  ```
  logic = SlicerBatchAnonymizeLogic()
  
        # Test algorithm with non-inverted threshold
        logic.process(None, None, None, None, None)
  ```
  Suggestion: Add tests with synthetic DICOM containing known identifiers that assert they are removed. Add a clear disclaimer in the module help and README.

### Catalog tracks a moving branch rather than a pinned revision
info; packaging; raised by haiku; **quote not found in source**
- **haiku** (info, high confidence, quote file not found) [`SlicerBatchAnonymize.json:1`](https://github.com/hina-shah/SlicerBatchAnonymize/blob/479ac03896c1732b3af6dee4865485bae770f8ec/SlicerBatchAnonymize.json#L1): scm_revision is 'main', so the code installed can change without a catalog update and the reviewed commit is not fixed. This is allowed but reduces reproducibility.
  ```
  "scm_revision": "main",
  ```
  Suggestion: Pin a reviewed commit hash in the catalog entry.

### README and UI text do not match the actual module
info; utility; raised by deepseek, haiku
- **deepseek** (info, high confidence, quote verified) [`README.md:13`](https://github.com/hina-shah/SlicerBatchAnonymize/blob/479ac03896c1732b3af6dee4865485bae770f8ec/README.md#L13): The module title is 'SlicerBatchAnonymize' (SlicerBatchAnonymize.py:25), so the documented navigation path is wrong. The Start button tooltip in the UI says 'Run deanonymization' (Resources/UI/SlicerBatchAnonymize.ui:204), which is the opposite of what the button does.
  ```
  - Go to Modules -> DSCI -> DSCI_Anonymizer
  ```
  Suggestion: Update the README path and the button tooltip.
- **haiku** (info, high confidence, quote verified) [`README.md:13`](https://github.com/hina-shah/SlicerBatchAnonymize/blob/479ac03896c1732b3af6dee4865485bae770f8ec/README.md#L13): README says 'Modules -> DSCI -> DSCI_Anonymizer', but the module is SlicerBatchAnonymize. The module metadata still has TODO comments and template text about the example module.
  ```
  - Go to Modules -> DSCI -> DSCI_Anonymizer
  ```
  Suggestion: Correct the module name and remove the template text.


## Reviewer summaries

### DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`): needs fixes
Small, self-contained scripted module: no network access, no pip installs, Apache-2.0 license, CMake installs the module file and resources. But for a tool whose only purpose is de-identification it clears only a handful of DICOM tags (PatientID, Study/Series UIDs, dates) and never clears PatientName, AccessionNumber, InstitutionName or private tags, and it writes crosswalk.csv mapping anonymized names to original input paths into the same output folder. It also removes the scene's subject-hierarchy singleton node and silently overwrites existing output files. Needs fixes before distribution.
Not checked: Could not verify the exact source revision 479ac03896c1732b3af6dee4865485bae770f8ec against the upstream repository; the catalog entry pins scm_revision 'main', so the reviewed content is the snapshot provided, not a resolved commit.; Could not run the module or build the extension, so runtime behavior (e.g. whether DICOMScalarVolumePlugin export actually preserves PatientName) is inferred from the code, not observed.; Could not inspect the binary PNG files (SlicerBatchAnonymize.png, Documentation/*.png) for embedded metadata.; Could not check upstream CI/build results or repository activity/maintenance history.
Questions for the author: Which DICOM tags does the exported .dcm series actually contain? Please confirm whether PatientName, AccessionNumber, InstitutionName and private tags are removed, and consider using Slicer's DICOM anonymization filters.; Why is crosswalk.csv (which maps anonymized names to original input paths) written into the anonymized output folder, and can it be moved or made opt-in?; Why is the scene's subject hierarchy node removed at line 593 instead of only the created items?

### Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`): no concerns
SlicerBatchAnonymize is a well-structured 3D Slicer scripted loadable module extension designed to batch anonymize DICOM images and export them with crosswalk mapping files. Inspection of the source code, CMake configuration, license, and catalog entry reveals no safety, packaging, licensing, or environmental concerns. All requirements are fully met. 🟢 Recommend merge.
Not checked: Execution of extension tests against a live DICOM dataset in Slicer

### Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`): needs fixes
I found no malicious code, network access, package installation, or unsafe deserialization in the inspected files. The main concerns are privacy-related: the export only explicitly overrides a few DICOM tags and never verifies that other identifiers are removed. Also, a stale birth-date variable can write another patient's date into output metadata, and the module changes global Slicer UI settings persistently. The module has no meaningful tests or de-identification disclaimer. Overall it needs fixes before it is offered to users for clinical data. I could not run the code or inspect Slicer's exporter.
Not checked: Did not run the code or install Slicer; the behavior of DICOMScalarVolumePlugin export regarding which source tags are copied was not verified.; Did not open the UI file SlicerBatchAnonymize/Resources/UI/SlicerBatchAnonymize.ui or the icon.; Did not verify the scm_url repository or revision 'main' against the commit reviewed; I relied only on the provided file contents.; Did not check the ExtensionsIndex schema or CI results for the catalog entry.

