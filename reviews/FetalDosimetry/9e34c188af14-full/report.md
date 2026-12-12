# AI review: FetalDosimetry

> **AI-generated review, not yet checked by a maintainer.** Several AI models (listed below) read this extension's source as text; nothing was run. Findings can be wrong. Quotes were checked automatically against the source; anything marked *unverified* may be invented. A Slicer maintainer's verdict, when there is one, is shown on the dashboard.

- Source: https://github.com/HarlleyHauradou/SlicerFetalDosimetry at commit `9e34c188af148fb13b0bb9794915d14ffb229fb1`
- Context: pull request 2471 to the Extensions Index
- Panel: full (Claude Sonnet 5.5 (`anthropic/claude-sonnet-5.5`), GPT-6.1 Terra (`openai/gpt-6.1-terra`), Gemini 4 Argon (`google/gemini-4-argon`))
- Reviewed 2026-12-10T10:52:45Z; cost $0.92
- Could not read the submission of claude (a garbled tool call), so its ratings and findings are missing; its answers when re-checking disagreements are still used.

## Overall

| Criterion | claude | gemini | gpt |
|---|---|---|---|
| safety | unknown | ok | blocking |
| environment | unknown | ok | ok |
| packaging | unknown | ok | unknown |
| license | unknown | ok | ok |
| soundness | unknown | ok | concern |
| utility | unknown | ok | minor |
| **overall** | minor issues | no concerns | needs fixes |

## What each reviewer says the extension does

- **claude**: Scripted Slicer module that estimates fetal dose in PET/CT of pregnant patients. It uses the uterus as a surrogate and combines an internal MIRD dose from PET (OpenDose S values) with an external CT dose from SSDE (AAPM 204/220). Intended for medical physicists, for research and education.
- **gemini**: FetalDosimetry estimates the radiation absorbed dose to the fetus (using the uterus as a surrogate) for pregnant patients undergoing PET/CT, combining internal PET dose (MIRD formalism with OpenDose S values) and external CT dose (AAPM 204/220 SSDE with tube-current modulation correction). It is designed for medical physicists, researchers, and educators in nuclear medicine and radiology.
- **gpt**: FetalDosimetry estimates fetal radiation dose from PET and CT images using uterine dose as a surrogate. It is intended for research and education users who work with nuclear medicine images and segmentations.

## Disagreements (start here)

### D1. Computing results can destroy an existing scene table selected only by name
single; category safety; raised by gpt; outcome after cross-examination: **real, info (2 of 2)**
- **gpt** (blocking, high confidence, quote verified) [`FetalDosimetry/FetalDosimetryLib/logic.py:445`](https://github.com/HarlleyHauradou/SlicerFetalDosimetry/blob/9e34c188af148fb13b0bb9794915d14ffb229fb1/FetalDosimetry/FetalDosimetryLib/logic.py#L445): If a scene already contains a table with either fixed result name, a computation for that component finds and clears its columns in _fillTable. Computing only the other component removes the matching table entirely. This can erase unrelated or previously saved analysis data without confirmation, including results from a prior patient.
  ```
          for result, name, headers, rows in ((pet, self.PET_TABLE, self.PET_HEADERS, self.petRows),
                                              (ct, self.CT_TABLE, self.CT_HEADERS, self.ctRows)):
              if result is None:
                  old = slicer.mrmlScene.GetFirstNodeByName(name)
                  if old is not None and old.IsA("vtkMRMLTableNode"):
                      slicer.mrmlScene.RemoveNode(old)
  ```
  Suggestion: Track module-owned output nodes with parameter-node references; create new outputs or ask before replacing existing data, and do not remove nodes merely because their names match.
- gpt on re-check: **real: yes, blocking**: FetalDosimetry/FetalDosimetryLib/logic.py:440-454 looks up fixed result names: `old = slicer.mrmlScene.GetFirstNodeByName(name)` followed by `slicer.mrmlScene.RemoveNode(old)` for an uncomputed component. For a computed component, lines 465-469 reuse the first matching table and lines 390-391 call `tableNode.RemoveAllColumns()`. FetalDosimetry/FetalDosimetry.py:1022 invokes this on computation. This can destroy unrelated or earlier in-scene table data without confirmation; it does not directly establish deletion of an already saved file. Protect existing nodes or ask before replacement.
- gemini on re-check: **real: yes, info**: In FetalDosimetry/FetalDosimetryLib/logic.py:440-456, writeTables uses fixed names 'FetalDosimetry PET (MIRD)' and 'FetalDosimetry CT (SSDE)' via GetFirstNodeByName, calling RemoveAllColumns() in _fillTable (line 391) or RemoveNode(old) (line 450) when a component is None. However, these are module-specific output table names created by the module itself to hold the latest calculation summary in the MRML scene; overwriting/removing the module's own named output table on re-computation is standard Slicer behavior and not a blocking safety issue.

### D2. A target on one CT slice is treated as outside every acquisition
single; category soundness; raised by gpt; outcome after cross-examination: **real, minor (2 of 2)**
- **gpt** (major, high confidence, quote verified) [`FetalDosimetry/FetalDosimetryLib/logic.py:232`](https://github.com/HarlleyHauradou/SlicerFetalDosimetry/blob/9e34c188af148fb13b0bb9794915d14ffb229fb1/FetalDosimetry/FetalDosimetryLib/logic.py#L232): When the target intersects exactly one CT slice, both targetRange endpoints are identical. The overlap function returns zero for that range, and computeCt marks every acquisition as non-covering even when its scan range contains the slice, yielding zero CT dose.
  ```
          mask = self.segmentMaskOnVolume(segmentationNode, targetSegmentId, ctVolumeNode)
          slices = np.where(mask.any(axis=(1, 2)))[0]
          if slices.size == 0:
              raise ValueError("The target segment does not intersect the CT volume")
          sCoords = self.sliceSCoordinates(ctVolumeNode)
          zs = sCoords[slices]
  ```
  Suggestion: Represent slice extent using slice boundaries or explicitly handle a single-slice target, and add a regression test.
- gpt on re-check: **real: yes, major**: FetalDosimetry/FetalDosimetryLib/logic.py:232-238 sets `targetRange = (float(zs.min()), float(zs.max()))`, identical for a one-slice target. ssde.py:39-43 computes `return max(0.0, hi - lo)`, so overlap is zero even if the scan contains that point. logic.py:268-275 sets `r = CtSeriesResult(s.name, zr, ov, ov > 0)` and excludes it; lines 82-84 sum only covering series. This silently produces zero CT dose in that case.
- gemini on re-check: **real: yes, minor**: In FetalDosimetry/FetalDosimetryLib/logic.py:237-238, targetRange is (float(zs.min()), float(zs.max())), and lines 270-271 check ov = ssde.overlap_mm(zr, targetRange) and r = CtSeriesResult(s.name, zr, ov, ov > 0). In FetalDosimetry/FetalDosimetryLib/ssde.py:39-43, overlap_mm computes max(0.0, hi - lo). If the target segment intersects only a single CT slice, zs.min() == zs.max(), so hi - lo == 0.0, ov == 0.0, and r.covers is False, yielding 0 CT dose even when the slice is within the scan range. In practice, a uterus segmentation spans multiple CT slices, making this an edge case (minor).

### D3. PDF can call an incomplete CT calculation below threshold without warning
single; category soundness; raised by gpt; outcome after cross-examination: **real, major (2 of 2)**
- **gpt** (major, high confidence, quote verified) [`FetalDosimetry/FetalDosimetryLib/logic.py:684`](https://github.com/HarlleyHauradou/SlicerFetalDosimetry/blob/9e34c188af148fb13b0bb9794915d14ffb229fb1/FetalDosimetry/FetalDosimetryLib/logic.py#L684): A covering acquisition with an unset zero CTDIvol is allowed and gets a warning in the results panel, but this warning is not added to the PDF's warnings. The report can therefore present a zero or underestimated dose as below the threshold even though a required CT dose input was missing; the same verdict is generated for explicitly partial estimates.
  ```
              cards = card(f"{only} · {'INTERNAL (MIRD)' if hasPet else 'EXTERNAL (SSDE)'}",
                           f"{total:.2f} mGy", "35%") + card("NOT COMPUTED", missing, "34%")
              totalTitle = f"FETAL DOSE · {only} ONLY"
              partial = (f"<p class='warn'>Partial estimate: only the {only} component was computed. "
                         f"The {missing} dose is not included.</p>")
          verdict = ("below the ~100 mGy threshold for deterministic effects" if total < 100 else
  ```
  Suggestion: Reject missing or nonpositive CTDIvol for covering acquisitions, propagate input completeness warnings to exports, and suppress threshold interpretations for incomplete estimates.
- gpt on re-check: **real: yes, major**: FetalDosimetry/FetalDosimetry.py:1019-1023 detects zero CTDI only as a local `zero` argument to `self.showSummary(zero)`; lines 1147-1148 show `warn.append("CTDIvol is zero for: " + ", ".join(zeroCtdi) + " (type it in step 4)")`. In logic.py:644-647 the PDF adds CT result warnings and modulation warnings, but not this zero-CTDI warning; lines 689-692 give the below-threshold verdict regardless. A partial-component report DOES explicitly warn that a component is missing (lines 684-688); the issue there is the unconditional threshold verdict, not absence of a partial-estimate warning.
- gemini on re-check: **real: yes, major**: In FetalDosimetry/FetalDosimetry.py:1020-1023 and 1147-1148, the GUI computes zero = [s.name for s in self.lastCt.series if s.covers and s.local.ctdivol_series <= 0] and displays a warning in the panel ('CTDIvol is zero for: ...'), but does not append this warning to self.lastCt.warnings. Consequently, logic.py:reportHtml (lines 644-692) does not include the zero-CTDIvol warning in the PDF report while still printing the verdict 'below the ~100 mGy threshold for deterministic effects' (line 689) and showing 0.00 mGy in the table. For partial estimates, however, lines 684-688 explicitly display a 'NOT COMPUTED' card, a 'PARTIAL ESTIMATE' warning, and 'ONLY' in the title. Omitting the zero-CTDIvol warning from the PDF report is a real soundness flaw.

### D4. Reports combine previously computed doses with current input metadata
single; category soundness; raised by gpt; outcome after cross-examination: **real, major (2 of 2)**
- **gpt** (major, high confidence, quote verified) [`FetalDosimetry/FetalDosimetry.py:1154`](https://github.com/HarlleyHauradou/SlicerFetalDosimetry/blob/9e34c188af148fb13b0bb9794915d14ffb229fb1/FetalDosimetry/FetalDosimetry.py#L1154): After a successful computation, changing the selected volume, radionuclide or source settings does not invalidate the stored lastPet/lastCt results or disable export. The PDF uses those old results with metadata read from the current controls, so it can attribute a previous patient's dose or different radionuclide's calculation to the newly selected inputs.
  ```
      def reportMeta(self):
          nuclide = self.nuclideCombo.currentText
          mass = self.phantomMasses.get(mird.normalize_name(self.targetEntry() or ""))
          sources = sorted({e for e in self.sourceMap().values()})
          meta = {
              "Date": datetime.datetime.now().strftime("%Y-%m-%d %H:%M"),
  ```
  Suggestion: Snapshot all report metadata together with the results, and invalidate or disable results and exports whenever a calculation input changes.
- gpt on re-check: **real: yes, major**: FetalDosimetry/FetalDosimetry.py:1011-1024 calculates `self.lastPet` and `self.lastCt` and enables export. The input connections at lines 380-412 update settings, and the only export-enabled assignments found are initialization and successful compute, with no input-change invalidation. Lines 1154-1169 read current selectors and controls, e.g. `"PET": self.logic.volumeLabel(self.petSelector.currentNode()),`; line 1195 passes `self.lastPet, self.lastCt, self.reportMeta()` together. The PDF may therefore label a prior calculation with changed inputs or another study's metadata.
- gemini on re-check: **real: yes, major**: In FetalDosimetry/FetalDosimetry.py:1011-1025, self.lastPet and self.lastCt are stored when onCompute runs and exportPdfButton is enabled. If the user subsequently modifies GUI inputs (such as petSelector, ctSelector, nuclideCombo, sourceMap, etc.) without clicking Compute again, and clicks Export PDF, onExportPdf (line 1195) calls self.reportMeta() (lines 1154-1180) which reads the current GUI widget states rather than the parameters used when self.lastPet / self.lastCt were computed. This can produce a PDF report with mismatched metadata and dose results.

### D5. Rating of safety
rating dispute; category safety; raised by claude, gemini, gpt; outcome after cross-examination: **settled by the findings: ok (blocking, ok)**
Ratings: claude unknown, gemini ok, gpt blocking
- gpt on re-check: **rating blocking**: The demonstrated data-loss path warrants blocking safety: FetalDosimetry/FetalDosimetryLib/logic.py:447-450 removes the first matching named table with `slicer.mrmlScene.RemoveNode(old)`, and lines 390-391 clear reused tables. The scene can subsequently be saved with data missing. I inspected computation and table-writing paths, startup sample-data registration (FetalDosimetry.py:64-94), and searched source for network, process execution, deserialization and file operations; this is not an exhaustive dependency or runtime audit. Exact repository revision could not be independently resolved with available tools.
- gemini on re-check: **rating ok**: Inspected all Python files in FetalDosimetry and FetalDosimetryLib. There are no network calls, subprocess invocations, eval/exec, unsafe deserialization, or hidden behaviors. File exports (exportCsv, exportPdf) use user-selected paths from QFileDialog. Updating the module's own named output tables in the MRML scene (D1) is normal Slicer module behavior, not a safety defect.

### D6. Rating of soundness
rating dispute; category soundness; raised by claude, gemini, gpt; outcome after cross-examination: **settled: concern (concern, concern)**
Ratings: claude unknown, gemini ok, gpt concern
- gpt on re-check: **rating concern**: The zero-overlap computation for a single-slice target and inconsistent report state are substantive correctness defects. For example, FetalDosimetry/FetalDosimetryLib/logic.py:270-271 uses `ov = ssde.overlap_mm(zr, targetRange)` and `r = CtSeriesResult(s.name, zr, ov, ov > 0)`; FetalDosimetry/FetalDosimetry.py:1195 exports stored results with current metadata. I inspected the computation, UI state, and reporting paths and the synthetic tests in FetalDosimetry.py:1206-1225; no Slicer execution was available. These are non-blocking ordinary soundness issues under the index admission policy.
- gemini on re-check: **rating concern**: The module is well-structured and tested, but has real soundness issues around report generation and edge cases: D4 (reportMeta reads current GUI state rather than the state at computation time, allowing mismatched metadata and results in exported PDFs), D3 (missing warning in PDF when a covering CT series has CTDIvol == 0), and D2 (single-slice target segmentation has 0 mm z-interval length and is treated as non-overlapping). These warrant a 'concern' rating on soundness.


## Findings from some reviewers

### PDF export leaves a patient image in a predictable temporary file
minor; safety; raised by gpt
- **gpt** (minor, high confidence, quote verified) [`FetalDosimetry/FetalDosimetryLib/logic.py:527`](https://github.com/HarlleyHauradou/SlicerFetalDosimetry/blob/9e34c188af148fb13b0bb9794915d14ffb229fb1/FetalDosimetry/FetalDosimetryLib/logic.py#L527): Exporting a CT-containing PDF writes the fused patient slice to a fixed temporary PNG, and this function does not remove it. The image may remain accessible to other local users or applications that can read the temporary directory, beyond the user-selected report location.
  ```
          flat = np.ascontiguousarray(rgb[::-1]).reshape(-1, 3)   # VTK origin is bottom-left
          image.GetPointData().SetScalars(numpy_support.numpy_to_vtk(flat, deep=True))
          path = os.path.join(slicer.app.temporaryPath, "FetalDosimetry_central_slice.png")
          writer = vtk.vtkPNGWriter()
          writer.SetFileName(path)
          writer.SetInputData(image)
  ```
  Suggestion: Convert the image in memory, or use a uniquely named private temporary file and delete it in a finally block.

### Single-component PDF export fails when the other volume is absent
minor; soundness; raised by gpt
- **gpt** (minor, high confidence, quote verified) [`FetalDosimetry/FetalDosimetry.py:1158`](https://github.com/HarlleyHauradou/SlicerFetalDosimetry/blob/9e34c188af148fb13b0bb9794915d14ffb229fb1/FetalDosimetry/FetalDosimetry.py#L1158): reportMeta calls volumeLabel for both selectors before dropping unused metadata. volumeLabel dereferences the node when modality is absent, so a CT-only workflow with no PET, or PET-only workflow with no CT, raises an exception instead of exporting the advertised PDF.
  ```
          meta = {
              "Date": datetime.datetime.now().strftime("%Y-%m-%d %H:%M"),
              "PET": self.logic.volumeLabel(self.petSelector.currentNode()),
              "CT": self.logic.volumeLabel(self.ctSelector.currentNode()),
              "Radionuclide": f"{nuclide}, T½ = {self.halfLifeMin():.6g} min (ICRP 107)",
  ```
  Suggestion: Build metadata only for computed components, or make volumeLabel handle None.

### Unescaped dynamic strings in PDF report HTML generation
minor; soundness; raised by gemini
- **gemini** (minor, high confidence, quote verified, other lines) [`FetalDosimetry/FetalDosimetryLib/logic.py:571`](https://github.com/HarlleyHauradou/SlicerFetalDosimetry/blob/9e34c188af148fb13b0bb9794915d14ffb229fb1/FetalDosimetry/FetalDosimetryLib/logic.py#L571): In `FetalDosimetryLogic.reportHtml()` and `_htmlTable()`, user-supplied and DICOM-derived strings (such as volume names, DICOM SeriesDescription, segment names, custom S-table filenames, and CT acquisition names) are interpolated directly into HTML without `html.escape()`. If a DICOM SeriesDescription, node name, or acquisition name contains `<` or `&` (e.g., `CT <1mm> & Pelvis`), `QTextDocument.setHtml()` can misparse the HTML structure and corrupt the rendered PDF report.
  ```
          def h(text):
              return (f"<p style='font-size:10.5pt; font-weight:bold; color:{self.TEAL}; "
                      f"margin-top:12px; margin-bottom:4px;'>{text}</p>")
  ```
  Suggestion: Escape dynamic text values using `html.escape(str(v))` before inserting them into HTML tables and key-value blocks in `_htmlTable`, `_kvTable`, and `reportHtml`.


## Reviewer summaries

### Claude Sonnet 5.5 (`anthropic/claude-sonnet-5.5`): minor issues
I read the module, library, CMake files, catalog entry and licensing section of the README. I found no safety or environment concerns. There is no network use except Slicer's checksummed SampleData download from the author's repository. There is no pip install, no eval/exec/pickle and no subprocess, and heavy imports are inside functions. CMake lists every Python file and resource the module imports. The code is Apache-2.0, and the bundled OpenDose CSV is CC BY-SA 4.0 with attribution. The remaining notes are minor: the entry's scm_revision is the moving branch "main", the sample data is fetched from "main" with pinned checksums, and the self-dose mass scaling may not suit a gravid uterus. Recommend merge.
Not checked: README.md in full; CSV data contents (S factors, radionuclides, phantom masses) and the binary test data; tests/ directory contents; Whether the commit/branch matches the reviewed commit 9e34c18; Runtime behavior in Slicer; numerical accuracy of the dosimetry against references

### Gemini 4 Argon (`google/gemini-4-argon`): no concerns
FetalDosimetry is a well-structured, self-contained scripted extension for estimating fetal (uterine) radiation dose from PET/CT studies using MIRD and SSDE formalisms. All three admission requirements are met: the code has no security or environment concerns, uses only Slicer-bundled Python libraries, has clear Apache 2.0 and CC BY-SA 4.0 licensing, and its CMake and catalog configurations are complete and accurate. Documentation, disclaimers, and test coverage are thorough.

🟢 Recommend merge
Not checked: Runtime execution of the module and self-tests inside a live 3D Slicer environment.; Contents of binary image and PDF files in docs/ and Resources/.

### GPT-6.1 Terra (`openai/gpt-6.1-terra`): needs fixes
The code and data have stated distribution terms, and CMake lists the inspected module files. Computing results can overwrite or remove an unrelated existing scene table with a matching name; this is a blocking data-loss risk. Several non-blocking report and calculation issues also merit correction. 🔴 Do not merge yet: fix the table data loss and verify the catalog source and revision.
Not checked: Could not access the remote catalog repository or resolve main to the supplied commit; the exact revision of the supplied checkout cannot be independently verified.; Could not run Slicer, build the extension, execute tests, or inspect CI results.; Could not independently retrieve OpenDose licensing terms or validate the numerical data and medical methodology against external references.; Binary test data and generated example PDF were not inspected.
Questions for the author: Can the catalog branch main be resolved to the supplied commit and the extension build verified by available CI?

