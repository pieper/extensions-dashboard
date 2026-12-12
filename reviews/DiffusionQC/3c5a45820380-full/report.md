# AI review: DiffusionQC

> **AI-generated review, not yet checked by a maintainer.** Several AI models (listed below) read this extension's source as text; nothing was run. Findings can be wrong. Quotes were checked automatically against the source; anything marked *unverified* may be invented. A Slicer maintainer's verdict, when there is one, is shown on the dashboard.

- Source: https://github.com/pnlbwh/SlicerDiffusionQC at commit `3c5a458203806c087193c8a822b637baba55fbb9`
- Context: Extensions Index catalog entry
- Panel: full (Claude Sonnet 5.5 (`anthropic/claude-sonnet-5.5`), GPT-6.1 Terra (`openai/gpt-6.1-terra`), Gemini 4 Argon (`google/gemini-4-argon`))
- Reviewed 2026-12-07T00:44:40Z; cost $0.93

## Overall

| Criterion | claude | gemini | gpt |
|---|---|---|---|
| safety | ok | ok | blocking |
| environment | minor | concern | concern |
| packaging | minor | ok | unknown |
| license | ok | ok | unknown |
| soundness | concern | concern | concern |
| utility | minor | ok | minor |
| **overall** | needs fixes | needs fixes | needs fixes |

## What each reviewer says the extension does

- **claude**: DiffusionQC provides a Slicer GUI module (GradQC) and a CLI module (diffusionQC). They flag likely artifact-corrupted diffusion gradients in DWI volumes using KL divergence between neighbouring slices. The user reviews the flags interactively, and the tool writes a pruned DWI plus QC CSV and NPY files.
- **gemini**: DiffusionQC provides automated quality control and interactive visual review for diffusion-weighted MRI (DWI) volumes in 3D Slicer. It computes Kullback-Leibler (KL) divergence between consecutive slices across diffusion gradients to flag signal dropouts and allows researchers to inspect, keep, or discard gradients before saving a cleaned DWI volume.
- **gpt**: DiffusionQC analyzes diffusion-weighted MRI gradients for potential signal defects and produces filtered images and QC reports. It is intended for researchers who want automatic processing or interactive review in 3D Slicer.

## Disagreements (start here)

### D1. Different input cases silently overwrite the same output files
single; category safety; raised by gpt; outcome after cross-examination: **real, minor (3 of 3)**
- **gpt** (blocking, high confidence, quote verified) [`diffusionqclib/diffusionqclib/gradient_process.py:204`](https://github.com/pnlbwh/SlicerDiffusionQC/blob/3c5a458203806c087193c8a822b637baba55fbb9/diffusionqclib/diffusionqclib/gradient_process.py#L204): For example, subject.v1.nrrd and subject.v2.nrrd both yield the prefix subject. Processing the second case in the same output directory silently replaces the first case's QC arrays and, in automatic mode or on Save, its reports and modified image; mask creation also uses the shared prefix. This can destroy results from a different case without a collision warning.
  ```
      # Determine outPrefix
      if outDir is None:
          outDir = dwiPath.dirname
      local.path(outDir).mkdir()
      
      inPrefix= os.path.splitext(os.path.splitext(dwiPath)[0])[0]
  ```
  Suggestion: Strip only the actual recognized image extension, check every destination for collisions, and require explicit confirmation or use unique output paths before overwriting.
- claude on re-check: **real: yes, minor**: gradient_process.py:209-210 builds outPrefix from basename after stripping two extensions, so subject.v1.nrrd and subject.v2.nrrd both give 'subject'. Outputs sharing a directory would overwrite each other. This is the tool's file naming convention and is not hidden or malicious. The user chooses the output directory, and GradQC.py:332-339 reuses existing results. It's an ordinary limitation, not a safety blocker.
- gpt on re-check: **real: yes, blocking**: diffusionqclib/diffusionqclib/gradient_process.py:209-210: `inPrefix= os.path.splitext(os.path.splitext(dwiPath)[0])[0]` and `outPrefix= os.path.join(outDir, os.path.basename(inPrefix))`. Both subject.v1.nrrd and subject.v2.nrrd therefore produce subject in the same output directory. Lines 38-39 use that prefix for generated masks; saveResults.py:15-16 opens reports with `"w"`, lines 27-31 save arrays, and line 73 writes the modified image without a collision check. This can destroy different cases' existing results. Array/report writes require processing to reach saveResults, which D4 may prevent on current NumPy; mask creation happens earlier.
- gemini on re-check: **real: yes, minor**: In diffusionqclib/diffusionqclib/gradient_process.py:209-210 and SlicerDiffusionQC/gradqclib/slicerUserInteraction.py:21-22, `inPrefix = os.path.splitext(os.path.splitext(dwiPath)[0])[0]` strips two extensions unconditionally (intended for `.nii.gz`). For single-extension filenames containing dots (e.g. `subject.v1.nrrd` and `subject.v2.nrrd`), both strip down to `subject` and write to `outPrefix + '_QC.npy'`, `outPrefix + '_modified.nrrd'`, etc. in `diffusionqclib/diffusionqclib/saveResults.py:13-32,73,91-99`. However, under the review policy, this is an ordinary filename-parsing bug in how `.nii.gz` vs `.nrrd` extensions are stripped, not a blocking safety issue.

### D2. Prior review sessions remain connected and save stale case results
single; category safety; raised by gpt; outcome after cross-examination: **real, major (3 of 3)**
- **gpt** (blocking, high confidence, quote verified) [`SlicerDiffusionQC/gradqclib/slicerUserInteraction.py:137`](https://github.com/pnlbwh/SlicerDiffusionQC/blob/3c5a458203806c087193c8a822b637baba55fbb9/SlicerDiffusionQC/gradqclib/slicerUserInteraction.py#L137): Each completed visual run creates another review instance and connects it to the same buttons; the disconnect logic at lines 145–165 is commented out. After processing a second case, pressing Save invokes both the current and prior instances, and finishInteraction writes each instance's case and output prefix. Thus saving the new case can silently overwrite the earlier case's outputs with stale review decisions.
  ```
      discardButton.connect('clicked(bool)', self.discardGradient)
      keepButton.connect('clicked(bool)', self.keepGradient)
      nextButton.connect('clicked(bool)', self.nextReview)
      sureButton.connect('clicked(bool)', self.makeSure)
      unsureButton.connect('clicked(bool)', self.makeUnsure)
      saveButton.connect('clicked(bool)', self.finishInteraction)
  ```
  Suggestion: Disconnect all prior session signals and observers before starting another review and during cleanup; make Save operate only on the active case.
- claude on re-check: **real: yes, minor**: slicerUserInteraction.py:135-143 connects new handlers on every run. The disconnect code at lines 145-165 is commented out, so earlier instances stay connected. Save then calls finishInteraction on each stale instance (lines 159-162). Each one rewrites its own case's outputs with the state it held. Those are usually the decisions the user already saved, so the overwrite is mostly harmless. It is a real soundness bug, but not a concrete-harm safety issue.
- gpt on re-check: **real: yes, blocking**: GradQC.py:389-399 creates a new `slicerGUI().slicerUserInterface(...)` on each visual GUI invocation using the same buttons. slicerUserInteraction.py:137-143 connects those buttons, including `saveButton.connect('clicked(bool)', self.finishInteraction)`, while lines 159-165 save the instance's stored input and prefix and leave disconnection commented out. Subsequent button actions can affect old reviews and Save can rewrite old case files with stale decisions. Additionally saveResults.py:107-109 always calls `saveTemporary(outPrefix, deletion, KLdiv, confidence, bvals)`; finishInteraction passes KLdiv=None, overwriting the case's KL divergence array. Requires successful visual sessions and retained signal connections; not runtime-tested.
- gemini on re-check: **real: yes, major**: In SlicerDiffusionQC/gradqclib/slicerUserInteraction.py:135-146, `slicerUserInterface` connects `saveButton.connect('clicked(bool)', self.finishInteraction)` and other buttons to `self`, while the disconnect logic at lines 146 and 153-165 is commented out. If multiple visual sessions are run in the same Slicer session, previous `slicerGUI` instances remain connected to `saveButton` and `finishInteraction` (lines 159-162) will invoke `saveResults` for each connected instance. Under the rubric, this is a GUI signal/lifecycle management soundness bug rather than a blocking security/safety issue.

### D3. Calling exit(0) on empty table selection terminates the Slicer application
partial; category soundness; raised by claude, gemini; outcome after cross-examination: **real, minor (2 of 3)**
- **claude** (minor, medium confidence, quote verified) [`SlicerDiffusionQC/gradqclib/slicerUserInteraction.py:251`](https://github.com/pnlbwh/SlicerDiffusionQC/blob/3c5a458203806c087193c8a822b637baba55fbb9/SlicerDiffusionQC/gradqclib/slicerUserInteraction.py#L251): `gradientUpdate` calls exit(0) on any exception, which could terminate Slicer. `nhdr_write` replaces sys.stdout and does not restore it if an exception occurs, so Slicer's console output could be lost. `onSelectMask` loads even an empty path, and `self.maskSelector` (always truthy) is used in a condition.
  ```
          try:
            index = self.tableHandle.selectedIndexes()[0]
          except:
            exit(0)
  ```
  Suggestion: Return silently instead of exit(0). Use try/finally in nhdr_write, or write to the file directly.
- **gemini** (major, high confidence, quote verified) [`SlicerDiffusionQC/gradqclib/slicerUserInteraction.py:250`](https://github.com/pnlbwh/SlicerDiffusionQC/blob/3c5a458203806c087193c8a822b637baba55fbb9/SlicerDiffusionQC/gradqclib/slicerUserInteraction.py#L250): `gradientUpdate` is connected to `qMRMLTableView.selectionChanged()`. When the selection is cleared (for instance, when the user closes the scene or deselects rows in the table), `selectedIndexes()` is empty, raising `IndexError`, and the `except:` block calls `exit(0)`. Calling `exit(0)` inside the Slicer GUI process raises `SystemExit` or terminates the entire Slicer application, causing the user to lose any unsaved work in Slicer.
  ```
        # Hack for omitting error when 'File-->Close Scene'
        try:
          index = self.tableHandle.selectedIndexes()[0]
        except:
          exit(0)
  ```
  Suggestion: Replace `exit(0)` with `return` so that an empty table selection simply does nothing instead of terminating Slicer.
- claude on re-check: **real: yes, minor**: slicerUserInteraction.py:250-254 has a bare except that calls exit(0) when selectedIndexes() is empty. It runs in a Qt slot, where SystemExit is likely to be reported as an error and unlikely to actually quit Slicer. It's a poor hack that should be fixed (return instead), but I did not verify that it terminates the application. Low severity.
- gpt on re-check: **real: unsure**: slicerUserInteraction.py:135 connects `selectionChanged()` to gradientUpdate; lines 250-254 do `index = self.tableHandle.selectedIndexes()[0]` and on any exception call `exit(0)`. An empty selection thus raises SystemExit in the callback, but the inspected code alone does not establish whether the embedded PythonQt/Slicer callback handler terminates the application or handles the exception; unsaved-work loss is not verified. Separately, nhdr_write.py:72-74 redirects `sys.stdout = f` and restores it only at lines 142-143, so an intervening exception can leave stdout redirected. GradQC.py:265-268 loads the mask path without checking emptiness, and lines 280-281 test the selector object rather than its path.
- gemini on re-check: **real: yes, major**: In SlicerDiffusionQC/gradqclib/slicerUserInteraction.py:248-254, `gradientUpdate` (connected to `self.tableHandle.connect('selectionChanged()', self.gradientUpdate)` at line 135) catches any exception when indexing `self.tableHandle.selectedIndexes()[0]` and calls `exit(0)`. Because this runs inside Slicer's main Python environment, `exit(0)` raises `SystemExit` / terminates the Slicer process when table selection becomes empty (such as when closing the scene or deselecting). Also in diffusionqclib/diffusionqclib/nhdr_write.py:73-74,143, `sys.stdout` is reassigned without a `try...finally` block.

### D4. Heterogeneous NumPy temporary serialization fails on current NumPy
single; category soundness; raised by gpt; outcome after cross-examination: **real, major (3 of 3)**
- **gpt** (major, high confidence, quote verified) [`diffusionqclib/diffusionqclib/gradient_process.py:232`](https://github.com/pnlbwh/SlicerDiffusionQC/blob/3c5a458203806c087193c8a822b637baba55fbb9/diffusionqclib/diffusionqclib/gradient_process.py#L232): The list mixes differently shaped image arrays and scalar values. Modern NumPy rejects implicit construction of such a ragged array; older versions that save it as an object array still encounter np.load's default allow_pickle=False in grad_process at line 131. Consequently normal processing cannot reach the QC calculation in these environments. This is a non-blocking correctness issue under the index admission policy.
  ```
      print("\n\nCalculating KL divergences ...\n\n")
  
      np.save(dqc_temp_file, [mri, M, grad_axis, slice_axis, totalGradients, visualMode])
      pool = multiprocessing.Pool()  # Use all available cores, otherwise specify the number you want as an argument
  ```
  Suggestion: Store numeric arrays and scalar metadata separately in a safe format and test against the NumPy version bundled with supported Slicer releases.
- claude on re-check: **real: yes, major**: gradient_process.py:234 calls np.save on a list mixing 4D/3D arrays and scalars. NumPy 1.24 and later raise ValueError for such ragged input. Older versions save an object array, and the np.load at line 131 then fails because allow_pickle defaults to False. Either way the processing step breaks on current NumPy, which Slicer bundles. It is a correctness bug, not a safety issue. The temp file is also written to $HOME (lines 24-26).
- gpt on re-check: **real: yes, major**: gradient_process.py:232-235: `np.save(dqc_temp_file, [mri, M, grad_axis, slice_axis, totalGradients, visualMode])`. This mixes differently dimensional image and mask arrays with scalars; current NumPy rejects implicit ragged-array conversion. Older NumPy versions that save an object array are also subject to the load default in versions where pickle is disabled: line 131 uses `np.load(dqc_temp_file)` without allow_pickle. This prevents normal QC on those versions; it is a substantial correctness defect, not a blocking admission safety defect. No execution was available.
- gemini on re-check: **real: yes, major**: In diffusionqclib/diffusionqclib/gradient_process.py:234, `np.save(dqc_temp_file, [mri, M, grad_axis, slice_axis, totalGradients, visualMode])` passes a Python list containing 4D/3D NumPy arrays and scalars to `np.save`, and line 131 calls `np.load(dqc_temp_file)` without `allow_pickle=True`. In NumPy >= 1.24, `np.array(...)` inside `np.save` raises `ValueError: setting an array element with a sequence` on inhomogeneous shapes, and in NumPy >= 1.16 loading an object array fails when `allow_pickle=False` (the default).

### D5. Rating of safety
rating dispute; category safety; raised by claude, gemini, gpt; outcome after cross-examination: **settled by the findings: concern (blocking, ok)**
Ratings: claude ok, gemini ok, gpt blocking
- claude on re-check: **real: no, info**: I found no network access, downloads, pickle of untrusted input, or concealed behavior. np.save/np.load use a temp file in $HOME that the extension writes itself. The exit(0) call, the output-name collisions and the stale handlers are ordinary bugs with no concrete harm path. Safety rating: ok. Not blocking.
- gpt on re-check: **rating blocking**: The safety rating of ok is not supported: gradient_process.py:209-210 computes a shared prefix for distinct dotted input names, and saveResults.py:15-16 uses `open(outPrefix+'_QC.csv', "w")` and `open(outPrefix+'_confidence.csv', "w")` without checking for another case's results. The stale signal connections at slicerUserInteraction.py:137-143 and save at 159-165 provide another path to unintended overwrite. These concrete data-loss paths warrant blocking safety fixes, not an inference of malicious intent. Inspected processing, save and GUI code plus repository-wide searches for network and execution APIs; external dependencies, runtime behavior and exact revision resolution were not independently verified.
- gemini on re-check: **rating ok**: Checked diffusionqclib/diffusionqclib/gradient_process.py, diffusionqclib/diffusionqclib/saveResults.py, diffusionqclib/diffusionqclib/nhdr_write.py, SlicerDiffusionQC/GradQC.py, and SlicerDiffusionQC/gradqclib/slicerUserInteraction.py. There is no malicious behavior, telemetry, unauthorized network access, or unsafe code execution; the issues raised in D1 and D2 are ordinary correctness/soundness bugs (extension stripping with `os.path.splitext` twice and undisconnected Qt signals), which the review policy explicitly states should not be labeled blocking safety concerns.


## Findings all reviewers agree on

### Build-time pip install with --upgrade bundles upgraded transitive dependencies (e.g. numpy) into Slicer's PYTHONPATH
major; environment; raised by claude, gemini, gpt
- **claude** (minor, medium confidence, quote verified) [`SuperBuild/External_python-diffusionqclib.cmake:18`](https://github.com/pnlbwh/SlicerDiffusionQC/blob/3c5a458203806c087193c8a822b637baba55fbb9/SuperBuild/External_python-diffusionqclib.cmake#L18): The build runs pip with the Slicer Python and --upgrade, with no version bounds, into a private prefix. Build results change over time. Because of --upgrade, newer-than-bundled versions of dependencies (for example numpy through nibabel) could also be pulled into the packaged extension and shadow Slicer's own copies.
  ```
  ${PYTHON_EXECUTABLE} -m pip install plumbum nibabel pynrrd
                                  --prefix "${python_packages_DIR_NATIVE_DIR}" --upgrade
  ```
  Suggestion: Pin compatible versions, and drop --upgrade or use --no-deps for packages Slicer bundles.
- **gemini** (major, high confidence, quote verified) [`SuperBuild/External_python-diffusionqclib.cmake:15`](https://github.com/pnlbwh/SlicerDiffusionQC/blob/3c5a458203806c087193c8a822b637baba55fbb9/SuperBuild/External_python-diffusionqclib.cmake#L15): Running `pip install plumbum nibabel pynrrd --prefix ... --upgrade` at build time without `--no-deps` or constraints downloads and upgrades transitive dependencies (including `numpy` and `packaging` required by `nibabel` and `pynrrd`) into the extension's bundled Python package directory, which is prepended to `PYTHONPATH` for the entire Slicer session. Bundling a separate, newer copy of `numpy` in the extension's site-packages can conflict with Slicer's built-in `numpy` and compiled C/C++/VTK/ITK extensions across all of Slicer, even for users who never open `GradQC`.
  ```
  set(_install_deps COMMAND ${CMAKE_COMMAND}
      -E env
      PYTHONNOUSERSITE=1
      ${PYTHON_EXECUTABLE} -m pip install plumbum nibabel pynrrd
                                  --prefix "${python_packages_DIR_NATIVE_DIR}" --upgrade
      )
  ```
  Suggestion: Avoid `--upgrade` or avoid pulling already-bundled Slicer packages such as `numpy` into the extension prefix, or install required packages on demand via `slicer.util.pip_install` when the module is actually used.
- **gpt** (minor, medium confidence, quote verified) [`SuperBuild/External_python-diffusionqclib.cmake:15`](https://github.com/pnlbwh/SlicerDiffusionQC/blob/3c5a458203806c087193c8a822b637baba55fbb9/SuperBuild/External_python-diffusionqclib.cmake#L15): The unpinned build-time pip install resolves current packages and their dependencies, which can include a separate NumPy under the extension prefix. Depending on pip resolution and Slicer's launcher path ordering, this may conflict with Slicer's bundled packages; the exact resolved package set was not available. This is not an install at Slicer startup.
  ```
  set(_install_deps COMMAND ${CMAKE_COMMAND}
      -E env
      PYTHONNOUSERSITE=1
      ${PYTHON_EXECUTABLE} -m pip install plumbum nibabel pynrrd
                                  --prefix "${python_packages_DIR_NATIVE_DIR}" --upgrade
  ```
  Suggestion: Review and constrain the dependency strategy against supported Slicer versions, avoid bundling conflicting Slicer-provided packages, and record or inspect resolved artifacts.

### Inter-process hand-off via np.save of a heterogeneous list breaks on current numpy
major; soundness; raised by claude, gemini, gpt
- **claude** (major, medium confidence, quote verified) [`diffusionqclib/diffusionqclib/gradient_process.py:131`](https://github.com/pnlbwh/SlicerDiffusionQC/blob/3c5a458203806c087193c8a822b637baba55fbb9/diffusionqclib/diffusionqclib/gradient_process.py#L131): `process()` saves a list of arrays of different shapes plus scalars with `np.save`. Numpy 1.24+ raises a ValueError for ragged input. Older numpy writes a pickled object array that `np.load` cannot read by default (allow_pickle=False since 1.16.3). Either way, `grad_process` fails on recent Slicer builds and the CLI and GUI processing break. The temp file is also written to $HOME, and its name depends only on the PID.
  ```
  mri, M, grad_axis, slice_axis, totalGradients, visualMode= np.load(dqc_temp_file)
  ```
  Suggestion: Pass the data to worker processes via Pool initializer arguments or globals, or use tempfile and separate arrays. Do not rely on pickled object arrays.
- **gemini** (major, high confidence, quote verified) [`diffusionqclib/diffusionqclib/gradient_process.py:234`](https://github.com/pnlbwh/SlicerDiffusionQC/blob/3c5a458203806c087193c8a822b637baba55fbb9/diffusionqclib/diffusionqclib/gradient_process.py#L234): `np.save` is called with a heterogeneous Python list `[mri, M, grad_axis, slice_axis, totalGradients, visualMode]` where `mri` (4D), `M` (3D), and scalar elements have different shapes. In NumPy >= 1.19 (bundled in Slicer 5.x), converting ragged sequences to an object array without `dtype=object` raises `ValueError: setting an array element with a sequence`. Furthermore, `np.load(dqc_temp_file)` at line 131 is called without `allow_pickle=True`, which fails in NumPy >= 1.16.3 when loading object arrays. As a result, the CLI processing fails at runtime in modern Slicer.
  ```
      np.save(dqc_temp_file, [mri, M, grad_axis, slice_axis, totalGradients, visualMode])
  ```
  Suggestion: Use `np.savez` with named arrays/scalars or pass `allow_pickle=True` with an explicit object array / pickle / shared memory instead of saving a ragged list with `np.save`.
- **gpt** (major, high confidence, quote verified) [`diffusionqclib/diffusionqclib/gradient_process.py:232`](https://github.com/pnlbwh/SlicerDiffusionQC/blob/3c5a458203806c087193c8a822b637baba55fbb9/diffusionqclib/diffusionqclib/gradient_process.py#L232): The filename is HOME/tmp_dqc_<pid>.npy (lines 23–26), and it contains the complete MRI and mask. Removal occurs only after successful worker completion at line 246; failures or interruptions leave the data behind. Default file permissions may allow other local users to read the image where the home directory is traversable, and users are not offered a choice of temporary location.
  ```
      print("\n\nCalculating KL divergences ...\n\n")
  
      np.save(dqc_temp_file, [mri, M, grad_axis, slice_axis, totalGradients, visualMode])
      pool = multiprocessing.Pool()  # Use all available cores, otherwise specify the number you want as an argument
  
      res = pool.map_async(grad_process, range(mri.shape[grad_axis]))
  ```
  Suggestion: Use a private temporary directory and restrictive permissions, ensure removal in a finally block, and avoid copying sensitive data to persistent home storage where possible.


## Findings from some reviewers

### Baseline test can report success despite incorrect results
minor; utility; raised by gpt
- **gpt** (minor, high confidence, quote verified) [`Test/run_test.py:54`](https://github.com/pnlbwh/SlicerDiffusionQC/blob/3c5a458203806c087193c8a822b637baba55fbb9/Test/run_test.py#L54): Positive and negative differences can cancel, negative-only errors pass, and failures are only printed rather than causing a nonzero exit. CI can therefore pass with incorrect QC outputs.
  ```
          failed= 0
          for attr in 'csv qc kl con dwi'.split(' '):
  
              if (eval(attr) - eval(attr+'_test')).sum()>eps:
                  failed+=1
                  print('{} : {} test failed'.format(case, attr))
  ```
  Suggestion: Use appropriate absolute-tolerance array assertions and exit nonzero for any mismatch.

### Broken Slicer version check and invalid slicer.cli.run call signature
minor; soundness; raised by gemini
- **gemini** (minor, high confidence, quote verified) [`SlicerDiffusionQC/GradQC.py:365`](https://github.com/pnlbwh/SlicerDiffusionQC/blob/3c5a458203806c087193c8a822b637baba55fbb9/SlicerDiffusionQC/GradQC.py#L365): In Slicer 5.x, `slicer.app.majorVersion` is 5 and `slicer.app.minorVersion` is 0, 2, 4, 6, 8, etc. Because `slicer.app.minorVersion > 10` is `False` for Slicer 5.0–5.10, this check takes the legacy Slicer 4.10 branch instead of the intended modern branch (though `slicer.cli.run(module, None, parameters)` happens to still work, whereas `slicer.cli.run(module, parameters)` passes `parameters` as the `node` argument!). In fact, `slicer.cli.run(diffusionQCcli, None, parameters)` is the valid signature in both Slicer 4 and 5, while `slicer.cli.run(diffusionQCcli, parameters)` fails when `minorVersion > 10`.
  ```
      if slicer.app.minorVersion>10:
        # Slicer 4.11
        cliNode= slicer.cli.run(diffusionQCcli, parameters)
      else:
        # Slicer 4.9, 4.10
        cliNode= slicer.cli.run(diffusionQCcli, None, parameters)
  ```
  Suggestion: Always call `slicer.cli.run(diffusionQCcli, None, parameters)`.

### Global NumPy printoptions mutation and unsafe sys.stdout redirection in nhdr_write.py
minor; environment; raised by gemini
- **gemini** (minor, high confidence, quote verified) [`diffusionqclib/diffusionqclib/nhdr_write.py:12`](https://github.com/pnlbwh/SlicerDiffusionQC/blob/3c5a458203806c087193c8a822b637baba55fbb9/diffusionqclib/diffusionqclib/nhdr_write.py#L12): Importing `diffusionqclib.nhdr_write` or `diffusionqclib.bval_bvec_io` mutates global NumPy print options (`np.set_printoptions(precision=17, suppress=True)`) for the entire Slicer Python process. In addition, `nhdr_write` temporarily redirects `sys.stdout = f` (lines 73-74, 143) without a `try...finally` block, which leaves `sys.stdout` pointing to a file if an exception occurs while writing the header.
  ```
  PRECISION= 17
  # np.set_printoptions(precision= PRECISION, suppress= True, floatmode= 'maxprec')
  np.set_printoptions(precision= PRECISION, suppress= True)
  ```
  Suggestion: Use local formatting or `np.printoptions` context manager, and write to the file handle directly with `f.write(...)` or `print(..., file=f)` instead of reassigning `sys.stdout`.

### IndexError in nextReview() when wrapping around the end of the gradient list
minor; soundness; raised by gemini
- **gemini** (minor, high confidence, quote verified) [`SlicerDiffusionQC/gradqclib/slicerUserInteraction.py:323`](https://github.com/pnlbwh/SlicerDiffusionQC/blob/3c5a458203806c087193c8a822b637baba55fbb9/SlicerDiffusionQC/gradqclib/slicerUserInteraction.py#L323): In `nextReview()`, if the current gradient index is after the last unsure gradient in the array, `i` is incremented in the `while self.confidence[i]:` loop until it reaches `len(self.confidence)` without wrapping around (because the wrap-around check is commented out), raising an `IndexError`.
  ```
        while self.confidence[i]: # While sure, continue looping for the next unsure
          i+=1
  
         # if i== len(self.confidence):
         #   i= 0 # force to start from beginning
  ```
  Suggestion: Uncomment the wrap-around logic `if i == len(self.confidence): i = 0` inside the `while` loop.

### Questionable `import mrml` at module import
minor; soundness; raised by claude
- **claude** (minor, low confidence, quote verified) [`SlicerDiffusionQC/GradQC.py:2`](https://github.com/pnlbwh/SlicerDiffusionQC/blob/3c5a458203806c087193c8a822b637baba55fbb9/SlicerDiffusionQC/GradQC.py#L2): GradQC.py imports a top-level `mrml` module that is not a standard Slicer Python module. If absent on current Slicer, the module fails to load. It is unused in the file.
  ```
  import vtk, qt, ctk, slicer, mrml
  ```
  Suggestion: Remove the unused import.

### Use of removed APIs (nibabel get_data) with unpinned latest nibabel
minor; soundness; raised by claude
- **claude** (minor, high confidence, quote verified) [`diffusionqclib/diffusionqclib/gradient_process.py:60`](https://github.com/pnlbwh/SlicerDiffusionQC/blob/3c5a458203806c087193c8a822b637baba55fbb9/diffusionqclib/diffusionqclib/gradient_process.py#L60): The superbuild installs the newest nibabel, which no longer has `Nifti1Image.get_data()` (removed in nibabel 5). NIfTI masks therefore crash. `distutils` is also deprecated and removed in Python 3.12.
  ```
  return img.get_data()
  ```
  Suggestion: Use np.asanyarray(img.dataobj) or get_fdata(). Replace distutils.spawn.find_executable with shutil.which.

### Placeholder CLI documentation and legacy targets
info; utility; raised by claude
- **claude** (info, high confidence, quote verified) [`diffusionQC/diffusionQC.xml:5`](https://github.com/pnlbwh/SlicerDiffusionQC/blob/3c5a458203806c087193c8a822b637baba55fbb9/diffusionQC/diffusionQC.xml#L5): The CLI XML has 'TBD' description and acknowledgements. The README targets Slicer 4.9/4.10 and Python 2.7, so compatibility with current Slicer is unverified. The test script depends on `git lfs` and `eval`, and its pass/fail check is weak (sum of differences).
  ```
  <description><![CDATA[TBD]]></description>
  ```
  Suggestion: Fill in documentation, state supported Slicer versions, and add a research-use disclaimer in the module help.


## Reviewer summaries

### Claude Sonnet 5.5 (`anthropic/claude-sonnet-5.5`): needs fixes
I read the CMake and superbuild files, both modules, diffusionqclib and the license. I found no malicious behaviour, no network access, and no data leaving the machine. The license is BSD-style and permits distribution. Problems are mainly robustness and environment. The multiprocessing hand-off is likely to fail on current Slicer/numpy. The package build pip-installs unpinned dependencies with --upgrade. The code relies on removed APIs (nibabel get_data). GradQC.py has a questionable `import mrml`. The code targets Python 2.7 era Slicer 4.9–4.11. These are non-blocking correctness and maintenance issues, so the overall rating is "needs fixes". I did not run the code, and I could not confirm that the pinned revision exists, because the entry uses the moving branch "master".
Not checked: Did not run or build the extension on any Slicer version.; Could not confirm that the 'master' revision resolves to commit 3c5a458.; Git LFS test data contents (pointer files only visible).; Behaviour of the pip-installed dependencies at build time on the factory machines.
Questions for the author: Has the module been tested on a current Slicer release (5.x, Python 3.9+, numpy 1.2x)? Does np.save of the ragged list in gradient_process.py work there?; Can scm_revision be pinned to a specific commit or tag instead of 'master'?; Is `import mrml` in GradQC.py needed?

### Gemini 4 Argon (`google/gemini-4-argon`): needs fixes
DiffusionQC is a legitimate diffusion MRI gradient quality-control extension from Brigham and Women's Hospital with a clear BSD/Slicer-style license, good documentation, and no safety or security issues. However, it has several compatibility and environment issues on modern Slicer 5: its SuperBuild runs `pip install ... --upgrade` into a prefix added to Slicer's `PYTHONPATH` (risking conflicting `numpy` versions across Slicer), `gradient_process.py` saves and loads a ragged list with `np.save`/`np.load` (which fails in NumPy >= 1.19), and `slicerUserInteraction.py` calls `exit(0)` on empty table selection (which can terminate the Slicer GUI).
Not checked: Runtime execution of the CMake SuperBuild and Slicer GUI interaction could not be tested in this static review environment.; Git LFS binary payloads in Test/Baseline/*.nrrd (pointer files in the git checkout).
Questions for the author: Can `SuperBuild/External_python-diffusionqclib.cmake` be updated to avoid upgrading Slicer's bundled packages (like `numpy`) in the shared PYTHONPATH, and can `gradient_process.py` be updated for NumPy >= 1.19 compatibility in Slicer 5?

### GPT-6.1 Terra (`openai/gpt-6.1-terra`): needs fixes
The reviewed source has two concrete data-loss paths: different input filenames can share output names, and review callbacks from earlier runs remain connected. It also writes full image data to a predictable home-directory temporary file without guaranteed cleanup. The current NumPy serialization path is incompatible with modern NumPy. 🔴 Do not merge yet: prevent unintended overwrites and protect temporary image data; also verify the catalog revision and external build dependencies.
Not checked: No code, build, tests, or Slicer session were run; there was no shell or network access.; The supplied source snapshot was reviewed as provided; the commit SHA and the catalog's moving master revision could not be independently resolved or compared.; Resolved pip package versions, downloaded artifacts and their licenses, SlicerDMRI's implementation, and final package license inclusion were not inspected.; Git LFS test images and binary sample assets were not inspected; no clinical validation or maintenance history was independently verified.
Questions for the author: How is the active catalog branch tied to the supplied commit, and can the final package and dependency licenses be verified?

