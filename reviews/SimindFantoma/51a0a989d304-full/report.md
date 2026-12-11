# AI review: SimindFantoma

> **AI-generated review, not yet checked by a maintainer.** Several AI models (listed below) read this extension's source as text; nothing was run. Findings can be wrong. Quotes were checked automatically against the source; anything marked *unverified* may be invented. A Slicer maintainer's verdict, when there is one, is shown on the dashboard.

- Source: https://github.com/ESCUDO-group/SlicerSimindFantoma.git at commit `51a0a989d3043e31f05072e3388b3321ce4f61cb`
- Context: pull request 2473 to the Extensions Index
- Panel: full (Claude Sonnet 5.5 (`anthropic/claude-sonnet-5.5`), GPT-6.1 Terra (`openai/gpt-6.1-terra`), Gemini 4 Argon (`google/gemini-4-argon`))
- Reviewed 2026-12-11T22:27:44Z; cost $0.30

## Overall

| Criterion | claude | gemini | gpt |
|---|---|---|---|
| safety | ok | ok | ok |
| environment | ok | ok | ok |
| packaging | ok | ok | unknown |
| license | minor | ok | ok |
| soundness | minor | ok | minor |
| utility | minor | ok | minor |
| **overall** | minor issues | no concerns | incomplete |

## What each reviewer says the extension does

- **claude**: A scripted Slicer module that builds an 8-bit Zubal-style voxel phantom (.dat + .zub, plus report files) for the SIMIND Monte Carlo program. It uses a patient CT, a segmentation (for example from TotalSegmentator) and a CSV table that maps segment names to .zub codes. It is for teaching and research in nuclear medicine dosimetry.
- **gemini**: SimindFantoma is a 3D Slicer scripted module for nuclear medicine researchers and educators that builds an 8-bit Zubal-style voxelized phantom (.dat and .zub files) for the SIMIND Monte Carlo simulation program from a patient CT volume and segmentation. It maps segmented anatomical structures (such as those produced by TotalSegmentator) to SIMIND organ codes, densities, and activities, and outputs the reoriented voxel array alongside summary reports.
- **gpt**: SimindFantoma converts a patient CT and reviewed segmentation into a voxel phantom and material table for SIMIND. It is intended for nuclear medicine teaching and research, not clinical use.

## Findings from some reviewers

### Export errors can leave partial output that prevents retry
minor; soundness; raised by gpt
- **gpt** (minor, high confidence, quote verified) [`SimindFantoma/SimindFantoma.py:187`](https://github.com/ESCUDO-group/SlicerSimindFantoma/blob/51a0a989d3043e31f05072e3388b3321ce4f61cb/SimindFantoma/SimindFantoma.py#L187): The binary file is written before the table and reports. For example, a custom new structure name outside Latin-1 makes the table write fail after the binary exists; the next attempt with the same name is then rejected by the existing-file check, leaving incomplete output.
  ```
          zub = nucleo.escribir_zub(p["lineas"], p["entradas"], p["fin"], p["usados"],
                                    p["actividad_cero"])
          salida.tofile(rutas["dat"])
          with open(rutas["zub"], "w", encoding="latin-1", newline="") as f:
              f.write(zub)
  ```
  Suggestion: Validate encodings and other inputs before writing, then stage output in temporary files and clean up or atomically publish the completed set.

### Missing-segment CSV does not escape segment names
minor; soundness; raised by gpt
- **gpt** (minor, high confidence, quote verified) [`SimindFantoma/SimindFantomaLib/nucleo.py:34`](https://github.com/ESCUDO-group/SlicerSimindFantoma/blob/51a0a989d3043e31f05072e3388b3321ce4f61cb/SimindFantoma/SimindFantomaLib/nucleo.py#L34): A segment name containing a semicolon, quote, or newline is written without CSV escaping. The suggested rows can consequently be split across columns or records when the user edits or imports them.
  ```
  def filas_faltantes_csv(faltantes):
      """Texto CSV con una fila por segmento faltante, listo para completar el código."""
      filas = [CABECERA_TABLA] + [f"{n};;10;;;;por completar;" for n in faltantes]
      return "\r\n".join(filas) + "\r\n"
  ```
  Suggestion: Generate rows with csv.writer and an explicit semicolon delimiter, and handle spreadsheet formula-like names safely.

### Phantom composition runs synchronously in the GUI
minor; soundness; raised by gpt
- **gpt** (minor, high confidence, quote verified) [`SimindFantoma/SimindFantoma.py:105`](https://github.com/ESCUDO-group/SlicerSimindFantoma/blob/51a0a989d3043e31f05072e3388b3321ce4f61cb/SimindFantoma/SimindFantoma.py#L105): Generation is invoked directly from the button handler, and composition iterates over whole-volume masks for each segment. Large CTs and segmentations can leave Slicer unresponsive until processing finishes.
  ```
              logica = SimindFantomaLogic()
              preparado = logica.revisar(seg, self.zub.currentPath, self.tabla.currentPath,
                                         self.cero.checked, self.sin_tabla.checked)
              if exportar:
                  texto = logica.generar(ct, seg, preparado, self.carpeta.directory,
                                         self.nombre.text.strip())
  ```
  Suggestion: Provide progress and cancellation and move computational work off the UI thread where compatible with Slicer APIs.

### Redistribution permission for the SIMIND/Zubal-derived .zub table is asserted but not documented
minor; license; raised by claude
- **claude** (minor, medium confidence, quote verified) [`README.md:123`](https://github.com/ESCUDO-group/SlicerSimindFantoma/blob/51a0a989d3043e31f05072e3388b3321ce4f61cb/README.md#L123): The bundled phantom_corregido.zub is derived from third-party SIMIND/Zubal data. The README says it is redistributed with the permission of M. Ljungberg, but the file has no license or permission text and the MIT license explicitly does not cover it. Users and packagers cannot verify the terms.
  ```
  It is redistributed within this extension with the permission of
    M. Ljungberg.
  ```
  Suggestion: Add a THIRD_PARTY/NOTICE file or a header recording the permission (for example a quoted email or the license of the SIMIND distribution).

### Review step writes a CSV file to the output folder
minor; soundness; raised by claude, gemini
- **claude** (minor, medium confidence, quote verified) [`SimindFantoma/SimindFantoma.py:114`](https://github.com/ESCUDO-group/SlicerSimindFantoma/blob/51a0a989d3043e31f05072e3388b3321ce4f61cb/SimindFantoma/SimindFantoma.py#L114): The _ejecutar handler calls _guardar_faltantes when segments are missing, including on the read-only 'Revisar la asignación' click. It writes a new file to the output folder, which defaults to a ctkDirectoryButton default directory such as the current working directory. This is a surprise side effect, although the file never overwrites an existing one and the text says where it was written.
  ```
  except nucleo.SegmentosFaltantes as e:
              aviso = self._guardar_faltantes(e.faltantes)
  ```
  Suggestion: Write the missing-rows file only on 'Generar', or ask the user first.
- **gemini** (minor, high confidence, quote verified) [`SimindFantoma/SimindFantoma.py:114`](https://github.com/ESCUDO-group/SlicerSimindFantoma/blob/51a0a989d3043e31f05072e3388b3321ce4f61cb/SimindFantoma/SimindFantoma.py#L114): In `SimindFantomaWidget._ejecutar`, when `SegmentosFaltantes` is raised during `logica.revisar(...)`, `self._guardar_faltantes(e.faltantes)` writes `<nombre>_filas_faltantes.csv` into `self.carpeta.directory` even when `exportar=False` (i.e., when the user clicked "1. Revisar la asignación"). Additionally, `ctkDirectoryButton` defaults to the current working directory if the user has not yet chosen an output folder, and the README states "If a segment has no row in the table (and the 'omit' box is unticked), nothing is written". Writing a CSV file during a review-only action or to an unchosen default directory may surprise users.
  ```
          except nucleo.SegmentosFaltantes as e:
              aviso = self._guardar_faltantes(e.faltantes)
              self.informe.setPlainText(f"NO SE GENERÓ EL FANTOMA\n\n{e}\n\n{aviso}")
  ```
  Suggestion: Consider only writing `<nombre>_filas_faltantes.csv` when `exportar=True` (or via an explicit button), or verify that the user has explicitly selected an output directory before writing.

### No automated tests included in the repository
info; utility; raised by gemini
- **gemini** (info, high confidence, quote verified) [`SimindFantoma/CMakeLists.txt:5`](https://github.com/ESCUDO-group/SlicerSimindFantoma/blob/51a0a989d3043e31f05072e3388b3321ce4f61cb/SimindFantoma/CMakeLists.txt#L5): The extension does not include automated unit tests or a `ScriptedLoadableModuleTest` class, even though `SimindFantomaLib/nucleo.py` is cleanly separated from Slicer so that it can be tested standalone.
  ```
  set(MODULE_PYTHON_SCRIPTS
    ${MODULE_NAME}.py
    ${MODULE_NAME}Lib/__init__.py
    ${MODULE_NAME}Lib/nucleo.py
    )
  ```
  Suggestion: Add a `ScriptedLoadableModuleTest` subclass in `SimindFantoma.py` (or standalone CTest unit tests for `SimindFantomaLib/nucleo.py`) to verify `.zub` parsing, CSV planning, orientation permutation, and phantom composition.

### No automated tests; UI strings in Spanish only
info; utility; raised by claude
- **claude** (info, high confidence, quote verified) [`SimindFantoma/SimindFantoma.py:31`](https://github.com/ESCUDO-group/SlicerSimindFantoma/blob/51a0a989d3043e31f05072e3388b3321ce4f61cb/SimindFantoma/SimindFantoma.py#L31): nucleo.py is written to be testable without Slicer, but the repository has no tests, no sample data and no ScriptedLoadableModuleTest class. The UI and help text are Spanish only, which limits the wider Slicer community.
  ```
  parent.helpText = ("Genera un fantoma de 8 bits para SIMIND a partir de una CT "
  ```
  Suggestion: Add a basic self-test, and consider English labels or translations.


## Reviewer summaries

### Claude Sonnet 5.5 (`anthropic/claude-sonnet-5.5`): minor issues
I read all the Python code, both CMake files, the LICENSE and the README. I found no network access, no package installation, no subprocess, eval or pickle, and no import-time side effects. Dependencies are only numpy, vtk and Slicer. Output files are never overwritten, because the module refuses if any target exists. CMake installs every Python file and resource that is imported, and the icon file exists. The code is MIT. The bundled SIMIND/Zubal-derived .zub table is redistributed on the author's stated permission from M. Ljungberg, which I could not verify from the repository. There are minor soundness and utility gaps: the module writes a file during the review step, it has no tests, and its UI and docs are partly Spanish only. Nothing here blocks the three admission requirements.
Not checked: Contents of tabla_slicer_zubal_v3.csv and the rest of phantom_corregido.zub (only the first lines were read); Binary images and the icon; Actual permission from M. Ljungberg; Runtime behaviour in Slicer (cannot execute); Whether the main branch tip matches commit 51a0a989

### Gemini 4 Argon (`google/gemini-4-argon`): no concerns
SimindFantoma is a clean, well-documented scripted extension that generates 8-bit Zubal-style voxelized phantoms (`.dat` and `.zub`) for the SIMIND Monte Carlo program from a CT and segmentation. All source files, build scripts, and bundled resources were inspected at commit 51a0a989d3043e31f05072e3388b3321ce4f61cb. The extension uses only standard library and Slicer-bundled packages, performs no network or subprocess operations, checks against overwriting existing files, is MIT-licensed with documented permission to redistribute the `.zub` table, and has valid CMake packaging. Only non-blocking observations (writing `_filas_faltantes.csv` during the review step and the absence of automated unit tests) were noted. 🟢 Recommend merge.
Not checked: Runtime execution in 3D Slicer (static source review only); Independent verification of M. Ljungberg's redistribution permission for phantom_corregido.zub beyond the statement in README.md

### GPT-6.1 Terra (`openai/gpt-6.1-terra`): incomplete
The inspected source is small, uses local inputs and outputs, and includes distribution terms and a documented workflow. There are non-blocking robustness issues in export and CSV generation. Review incomplete: the available tools cannot verify the catalog repository or resolve its moving main revision to the supplied commit. 🔴 Do not merge yet: Review incomplete; verify repository accessibility and the selected revision.
Not checked: The provided source commit and the catalog's main branch could not be resolved or compared with the inspected files; repository accessibility and revision existence were not independently verified.; No Slicer build, runtime test, SIMIND integration test, automated checks, or CI results were available; code was not executed.; The submission checklist and previous catalog entry or review baseline were not available.; The underlying third-party permission document and external dependency or repository history were not independently accessible.
Questions for the author: Can you provide a permalink or other verification that the selected main revision corresponds to the intended source commit?

