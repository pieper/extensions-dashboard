# AI review: MedialSkeleton

> **AI-generated review, not yet checked by a maintainer.** Several AI models (listed below) read this extension's source as text; nothing was run. Findings can be wrong. Quotes were checked automatically against the source; anything marked *unverified* may be invented. A Slicer maintainer's verdict, when there is one, is shown on the dashboard.

- Source: https://github.com/JolleyLab/SlicerMedialSkeleton.git at commit `576240e686ee57882cf104f33d950952ba9d6179`
- Context: Extensions Index catalog entry
- Panel: triage (Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`), Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`), DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`))
- Reviewed 2026-12-03T22:05:11Z; cost $0.08

## Overall

| Criterion | deepseek | flash-lite | haiku |
|---|---|---|---|
| safety | minor | ok | ok |
| environment | minor | ok | ok |
| packaging | minor | ok | minor |
| license | ok | ok | ok |
| soundness | concern | ok | concern |
| utility | minor | ok | minor |
| **overall** | needs fixes | no concerns | minor issues |

## What each reviewer says the extension does

- **deepseek**: MedialSkeleton provides tools for creating medial skeletons/medial templates: two C++ CLI modules (SkeletonTool builds a Voronoi skeleton with pruning via qhull; InflateMedialModel inflates a medial surface) plus a Python module (Synthetic Skeleton) for interactively triangulating point labels into a synthetic medial model and writing .vtk/.cmrep outputs for CM-Rep fitting. It targets shape-analysis researchers working on cardiac/anatomical medial modeling.
- **flash-lite**: The MedialSkeleton extension provides 3D Slicer modules for creating, manipulating, and analyzing medial skeletons and synthetic medial models.
- **haiku**: MedialSkeleton is a 3D Slicer extension for creating medial (Voronoi) skeletons from surface models, with a scripted SyntheticSkeleton module for manual triangulation and CM-Rep file export, plus two C++ CLI tools (SkeletonTool, InflateMedialModel). It is aimed at shape-analysis researchers working with cm-rep.

## Disagreements (start here)

### D1. SkeletonTool hardcodes /dev/null as qhull error stream, likely breaking the CLI on Windows
partial; category soundness; raised by deepseek, haiku; outcome after cross-examination: **not re-checked**
- **deepseek** (major, medium confidence, quote verified) [`SkeletonTool/SkeletonTool.cxx:109`](https://github.com/JolleyLab/SlicerMedialSkeleton/blob/576240e686ee57882cf104f33d950952ba9d6179/SkeletonTool/SkeletonTool.cxx#L109): On Windows (a platform the catalog builds for) fopen("/dev/null","w") returns NULL, and that NULL is passed as the ferr stream to qh_zero/qh_new_qhull. Depending on qhull's NULL handling this either drops all diagnostics or dereferences a NULL FILE* and aborts, so the Voronoi skeleton module can fail or crash on Windows; the Python module also silently degrades because it only logs when slicer.modules.skeletontool is missing.
  ```
      static FILE* null = fopen("/dev/null", "w");
  ```
  Suggestion: Use a portable null sink (e.g. keep the stream on non-Windows and use stderr or a temporary file on Windows), or pass a real FILE* opened from the temporary directory and check fopen for NULL.
- **haiku** (minor, medium confidence, quote verified) [`SkeletonTool/SkeletonTool.cxx:103`](https://github.com/JolleyLab/SlicerMedialSkeleton/blob/576240e686ee57882cf104f33d950952ba9d6179/SkeletonTool/SkeletonTool.cxx#L103): SkeletonTool.cxx calls tmpnam(NULL) to create the qhull output file name, which is subject to a race between name generation and fopen. The file is written with fopen and later removed, so a local attacker could in principle pre-create or symlink the predictable name. Impact is limited to a local CLI run.
  ```
  char *fnPoints = tmpnam(NULL);
    string fnVoronoiOutput = string(fnPoints) + "_voronoi.txt";
  ```
  Suggestion: Use mkstemp or a QTemporaryFile-style helper in a per-user temp directory.

### D2. Rating of soundness
rating dispute; category soundness; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by majority: concern (2 of 3)**
Ratings: deepseek concern, flash-lite ok, haiku concern


## Findings from some reviewers

### Custom-data reader indexes lists with unvalidated values from the input .vtk file
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`SyntheticSkeleton/SyntheticSkeletonLib/CustomData.py:65`](https://github.com/JolleyLab/SlicerMedialSkeleton/blob/576240e686ee57882cf104f33d950952ba9d6179/SyntheticSkeleton/SyntheticSkeletonLib/CustomData.py#L65): When a model with 'TagPoints'/'TagTriangles' field data is loaded, indices stored in the file are used directly to index pointLabels/points/triangleLabels (also lines 93-96 and 103). A truncated or hand-edited file from another user raises IndexError inside setInputModelNode, aborting the load flow; this is a robustness issue, not memory unsafety.
  ```
        for i in range(0, ptsDBL.GetNumberOfValues(), 7):
          pointLabel = self.skeletonModel.pointLabels[int(ptsDBL.GetValue(i + 6))]
  ```
  Suggestion: Validate array lengths and index ranges before indexing and raise a user-visible error for malformed custom data.

### EndPlacementEvent observer removed from the wrong object, leaking the observer
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`SyntheticSkeleton/SyntheticSkeleton.py:890`](https://github.com/JolleyLab/SlicerMedialSkeleton/blob/576240e686ee57882cf104f33d950952ba9d6179/SyntheticSkeleton/SyntheticSkeleton.py#L890): The observer is added to the application interaction node (line 890) but removed from the helper markups node (pointListNode.RemoveObserver(self.endPlacementObserver), line 898), so the interaction-node observer is never removed. After toggling the delete/assign/flip modes repeatedly, multiple onEndTriangleSelectionEvent callbacks stay registered on the global interaction node and keep firing (and keep references to a widget that may be cleaned up).
  ```
        self.endPlacementObserver = interactionNode.AddObserver(slicer.vtkMRMLInteractionNode.EndPlacementEvent,
                                                                self.onEndTriangleSelectionEvent)
  ```
  Suggestion: Call interactionNode.RemoveObserver(self.endPlacementObserver); also clear self._observations when the placement mode is deactivated.

### InflateMedialModel errors abort the process instead of being reported
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`InflateMedialModel/InflateMedialModel.cxx:92`](https://github.com/JolleyLab/SlicerMedialSkeleton/blob/576240e686ee57882cf104f33d950952ba9d6179/InflateMedialModel/InflateMedialModel.cxx#L92): main() throws MedialModelException/ModelIOException (also line 213 'Triangle missing neighbor' and line 252 'Vertex traversal logic violation') and nothing catches them, so a non-triangular or non-manifold input produces std::terminate/abort (SIGABRT) rather than a CLI error message; Slicer then reports the module as crashed, and the Python side (createInflatedModel) swallows the failure entirely.
  ```
      if(c->GetNumberOfPoints() != 3)
        throw MedialModelException("Bad cell in input");
  ```
  Suggestion: Wrap the body of main() in try/catch and return EXIT_FAILURE with a message on stderr (or convert to vtkErrorMacro).

### Inflated-model failure is swallowed and then dereferenced as None
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`SyntheticSkeleton/SyntheticSkeleton.py:1043`](https://github.com/JolleyLab/SlicerMedialSkeleton/blob/576240e686ee57882cf104f33d950952ba9d6179/SyntheticSkeleton/SyntheticSkeleton.py#L1043): createInflatedModel logs any CLI exception only at debug level and returns None; save() then calls saveModel(inflatedModel, str(Path(outputDirectory) / f"{inflatedModel.GetName()}.vtk"), ...) (lines 979-982), raising AttributeError on None inside a button handler connected without tryWithErrorDisplay, so the user gets no dialog and an incomplete output set.
  ```
        except Exception as exc:
          logging.debug(exc)
          return None
  ```
  Suggestion: Report the failure to the user (slicer.util.errorDisplay) and guard save() against None results; saveCMRepFile has the same None-dereference risk when outputModel is None.

### Insecure/predictable temporary file created with tmpnam() and later deleted by name
minor; safety; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`SkeletonTool/SkeletonTool.cxx:103`](https://github.com/JolleyLab/SlicerMedialSkeleton/blob/576240e686ee57882cf104f33d950952ba9d6179/SkeletonTool/SkeletonTool.cxx#L103): tmpnam() returns a predictable name in a shared location and does not create the file, so another local process can pre-create or symlink that path before fopen truncates it (classic symlink/temp-file race, letting a local attacker influence which file gets overwritten). Later remove(fnPoints) (line 313) unlinks a path this program never created, so it can delete an unrelated pre-existing file.
  ```
    char *fnPoints = tmpnam(NULL);
    string fnVoronoiOutput = string(fnPoints) + "_voronoi.txt";
    cout << fnVoronoiOutput.c_str() << endl;
    FILE *output = fopen(fnVoronoiOutput.c_str(), "w");
  ```
  Suggestion: Use vtk_temp_file / QTemporaryFile or create the file inside the CLI's own temporary output directory with exclusive creation, and do not call remove() on a path that was not created by this process.

### Leftover undefined CMREP_SOURCE_DIR include path and placeholder metadata
minor; packaging; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`SkeletonTool/CMakeLists.txt:16`](https://github.com/JolleyLab/SlicerMedialSkeleton/blob/576240e686ee57882cf104f33d950952ba9d6179/SkeletonTool/CMakeLists.txt#L16): CMREP_SOURCE_DIR is never defined anywhere in the repository (the dijkstra headers are in-tree and already added via INCLUDE_DIRECTORIES dijkstra), so this expands to an invalid '/src/dijkstra' path; together with the placeholder <documentation-url>https://github.com/username/project</documentation-url> in SkeletonTool.xml line 7 and InflateMedialModel.xml line 7 it indicates unfinished packaging metadata. Harmless at build time but confusing.
  ```
  include_directories(${CMREP_SOURCE_DIR}/src/dijkstra)
  ```
  Suggestion: Remove the stale include_directories line and point documentation-url at the real README.

### Module self-test is a stub that only prints 'Test passed'
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`SyntheticSkeleton/SyntheticSkeleton.py:1130`](https://github.com/JolleyLab/SlicerMedialSkeleton/blob/576240e686ee57882cf104f33d950952ba9d6179/SyntheticSkeleton/SyntheticSkeleton.py#L1130): CTest registers this unittest (slicer_add_python_unittest in SyntheticSkeleton/CMakeLists.txt line 40), but it exercises no logic, so build-time testing provides no protection against regressions in the triangulation/serialization code; SyntheticSkeleton/Testing/Python/CMakeLists.txt also only contains a commented-out test.
  ```
    def test_SyntheticSkeleton1(self):
  
      self.delayDisplay('Test passed')
  ```
  Suggestion: Add at least one test that builds a small skeleton (points, triangle, save/reload of custom field data) and asserts the resulting polydata.

### No usage documentation, tutorial, or sample data
minor; utility; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`README.md:21`](https://github.com/JolleyLab/SlicerMedialSkeleton/blob/576240e686ee57882cf104f33d950952ba9d6179/README.md#L21): The README only names the three modules and shows screenshots; there is no step-by-step workflow (input requirements such as the mandatory 'Radius' point array, how to triangulate, how to save CM-Rep files), no sample data, and the tier-3 entry implies community support. New users must reverse-engineer the workflow from the UI.
  ```
  ### SkeletonTool (Command Line Program)
  
  Create a Voronoi skeleton using [qhull](https://github.com/qhull/qhull) from a volumetric input surface model with the
  option to enable additional cleaning (pruning) of hanging triangles of the resulting skeleton.
  ```
  Suggestion: Add a short tutorial with a sample surface model and the expected outputs.

### PIL (Pillow) used without being declared or guarded
minor; environment; raised by deepseek, haiku
- **deepseek** (minor, medium confidence, quote verified) [`SyntheticSkeleton/SyntheticSkeletonLib/Utils.py:76`](https://github.com/JolleyLab/SlicerMedialSkeleton/blob/576240e686ee57882cf104f33d950952ba9d6179/SyntheticSkeleton/SyntheticSkeletonLib/Utils.py#L76): hex2rgb is called from onInputSkeletonColorChanged (SyntheticSkeleton.py line 281) every time the skeleton color is changed. If the Slicer Python build does not ship Pillow, this raises ModuleNotFoundError in a GUI callback; the extension declares no dependency for it.
  ```
  def hex2rgb(hex):
    from PIL import ImageColor
    return np.array(ImageColor.getcolor(hex, "RGB")) / 255.0
  ```
  Suggestion: Implement hex parsing with qt.QColor (already imported) instead of PIL, or declare/handle the dependency.
- **haiku** (info, low confidence, quote verified) [`SyntheticSkeleton/SyntheticSkeletonLib/Utils.py:77`](https://github.com/JolleyLab/SlicerMedialSkeleton/blob/576240e686ee57882cf104f33d950952ba9d6179/SyntheticSkeleton/SyntheticSkeletonLib/Utils.py#L77): Utils.hex2rgb imports PIL, which Slicer's Python normally provides, but the dependency is not declared. This is low risk but worth noting.
  ```
  from PIL import ImageColor
      return np.array(ImageColor.getcolor(hex, "RGB")) / 255.0
  ```
  Suggestion: Confirm PIL is available in the targeted Slicer release or use a plain hex parser.

### Placeholder documentation URL and empty test
minor; utility; raised by haiku
- **haiku** (minor, high confidence, quote verified) [`SkeletonTool/SkeletonTool.xml:7`](https://github.com/JolleyLab/SlicerMedialSkeleton/blob/576240e686ee57882cf104f33d950952ba9d6179/SkeletonTool/SkeletonTool.xml#L7): The CLI XML documentation-url points to a placeholder, and SyntheticSkeletonTest.test_SyntheticSkeleton1 only calls delayDisplay, so no functional test runs. Users get little guidance on use.
  ```
  <documentation-url>https://github.com/username/project</documentation-url>
  ```
  Suggestion: Point documentation-url to the project README and add a real unit test.

### Triangle-label node references indexed with the point-label count
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`SyntheticSkeleton/SyntheticSkeletonLib/SkeletonModel.py:345`](https://github.com/JolleyLab/SlicerMedialSkeleton/blob/576240e686ee57882cf104f33d950952ba9d6179/SyntheticSkeleton/SyntheticSkeletonLib/SkeletonModel.py#L345): The Nth reference index for triangle labels is taken from len(self.pointLabels), so the reference index does not correspond to the triangle label position and can collide with an existing reference (and leaves gaps/duplicates). updateTriangleLabels() then re-reads references by index, so saved scenes can lose or mis-associate triangle labels.
  ```
      self.triangleLabels.append(TriangleLabel(scriptedNode))
      scriptedNode.SetAttribute("SyntheticSkeleton", self.syntheticSkeletonNode.GetID())
      self.syntheticSkeletonNode.SetNthNodeReferenceID(ATTR_TRIANGLE_LABELS, len(self.pointLabels), scriptedNode.GetID())
  ```
  Suggestion: Use len(self.triangleLabels) (before or after append, consistently) as the reference index.

### Unchecked file/parse operations in SkeletonTool
minor; soundness; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`SkeletonTool/SkeletonTool.cxx:225`](https://github.com/JolleyLab/SlicerMedialSkeleton/blob/576240e686ee57882cf104f33d950952ba9d6179/SkeletonTool/SkeletonTool.cxx#L225): fopen of the voronoi output is not checked (line 106), the istream reads are not checked, and m is an unsigned size_t that is decremented by 2 before 'new vtkIdType[m]'; a malformed or empty qhull output therefore yields a huge allocation or out-of-range access to ptin[ids[k]] instead of a clean error. new bool[nv] (line 148) is also never freed.
  ```
      size_t m;
      fin >> m;
      m -= 2;
      vtkIdType ip1, ip2; // reading first two points of cell
  ```
  Suggestion: Check fopen/istream state and validate m >= 2 and index ranges before allocating/using them.

### save() overwrites same-named .vtk/.cmrep files in the chosen output folder without confirmation
minor; safety; raised by deepseek
- **deepseek** (minor, high confidence, quote verified, other lines) [`SyntheticSkeleton/SyntheticSkeleton.py:963`](https://github.com/JolleyLab/SlicerMedialSkeleton/blob/576240e686ee57882cf104f33d950952ba9d6179/SyntheticSkeleton/SyntheticSkeleton.py#L963): The output directory is user-selected but may be a real data folder (default is slicer.app.temporaryPath); filenames are derived from MRML node names, so pressing Save twice or selecting a folder that already contains e.g. '<node>_syn_skeleton.vtk' silently overwrites the existing file with no warning or backup.
  ```
      outputDirectory = self.parameterNode.GetParameter(PARAM_OUTPUT_DIRECTORY)
      saveModel(outputModel, str(Path(outputDirectory) / f"{outputModel.GetName()}.vtk"), useRAS=useRAS)
  ```
  Suggestion: Warn or ask before overwriting existing files (or append a numeric suffix), as other Slicer save paths do.

### Stray '>' inside the geometry element in both CLI XML files
info; packaging; raised by deepseek
- **deepseek** (info, high confidence, quote verified) [`SkeletonTool/SkeletonTool.xml:69`](https://github.com/JolleyLab/SlicerMedialSkeleton/blob/576240e686ee57882cf104f33d950952ba9d6179/SkeletonTool/SkeletonTool.xml#L69): The extra '>' becomes character data inside the <geometry> element (same in InflateMedialModel.xml line 29). It appears to be tolerated by the XML parser today, but it is a latent parsing risk for the CLI descriptor and shows the files were not validated.
  ```
      <geometry type="model" reference="inputSurface">>
  ```
  Suggestion: Delete the stray '>'.

### cm-rep provenance relies on a README permission statement
info; license; raised by deepseek
- **deepseek** (info, medium confidence, quote verified) [`README.md:11`](https://github.com/JolleyLab/SlicerMedialSkeleton/blob/576240e686ee57882cf104f33d950952ba9d6179/README.md#L11): SkeletonTool/InflateMedialModel contain code derived from cm-rep (SkeletonTool/dijkstra/*, MeshTraversal.h, MedialException.h). Distribution permission is asserted by a listed contributor and copyright holder and License.txt is the standard Slicer BSD license, so distribution permission is documented; the upstream cm-rep license terms were not independently verifiable from this repository.
  ```
  Original cm-rep author [Paul Yushkevich](https://github.com/pyushkevich) granted permission to distribute the
  source/header files (**in the red boxes**) required to compile _InflateMedialModel_ and _SkeletonTool_ under
  the [Slicer BSD license](License.txt). We are thankful for his generosity.
  ```
  Suggestion: Add a short NOTICE naming the upstream cm-rep project and the files covered by the permission grant.

### qhull fetched at build time from a moving tag; catalog pins branch 'main'
info; packaging; raised by deepseek
- **deepseek** (info, high confidence, quote verified) [`SuperBuild/External_qhull.cmake:23`](https://github.com/JolleyLab/SlicerMedialSkeleton/blob/576240e686ee57882cf104f33d950952ba9d6179/SuperBuild/External_qhull.cmake#L23): The superbuild clones qhull from GitHub at tag 2020.2 (a tag, not a commit hash), and the catalog entry uses scm_revision "main", so the reviewed snapshot cannot be reproduced exactly at build time. This is normal for Slicer superbuild extensions and not a security finding, but it limits reproducibility of the reviewed code.
  ```
    ExternalProject_SetIfNotDefined(
      ${SUPERBUILD_TOPLEVEL_PROJECT}_${proj}_GIT_TAG
      "2020.2"
      QUIET
      )
  ```
  Suggestion: Pin qhull to a commit hash and consider a commit or release tag for scm_revision.


## Reviewer summaries

### DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`): needs fixes
No network access, telemetry, downloads at runtime, pip installs, or PyTorch; the Python module only touches the MRML scene and files the user picks. License is the Slicer BSD text with an explicit cm-rep permission statement in the README, and the catalog entry (scm_url, inner-build subdirectory, empty build_dependencies matching EXTENSION_DEPENDS "NA") is mechanically usable. Quality problems: SkeletonTool hardcodes fopen("/dev/null") and tmpnam(), which likely breaks it on Windows and creates a predictable temp path; several Python/C++ error paths swallow or abort instead of reporting; the module test is a stub. Admission requirements are met; findings are non-blocking ordinary bugs.

### Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`): no concerns
The MedialSkeleton extension is well-structured, follows Slicer conventions, and meets all safety, packaging, environment, license, soundness, and utility criteria.
Not checked: Detailed audit of all C++ files and algorithms in SkeletonTool and InflateMedialModel

### Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`): minor issues
Reviewed the catalog entry, the superbuild/CMake files, the SyntheticSkeleton Python module (main, Utils, Constants, CustomData, part of SkeletonModel), and the SkeletonTool/InflateMedialModel C++ headers and parts of their sources. No network calls, package installs at import, or obfuscated code were found. Concerns: SkeletonTool uses tmpnam() and a fixed /dev/null path (a temp-file race, minor); the catalog entry has no build_dependencies despite the Python module using slicer.util APIs (fine) and the C++ needing qhull built via superbuild. License is the Slicer BSD-style license, which covers distribution, though the README references permission for cm-rep sources. Rated needs-minor fixes, not blocking, on what I read; full C++ and remaining Python were not reviewed.
Not checked: Full SkeletonModel.py (only lines 1-200 read), including point/triangle logic and observers.; Most of SkeletonTool.cxx and InflateMedialModel.cxx (C++ processing logic, and the cleanup of file-based I/O beyond the temp-file handling).; dijkstra/VTKMeshShortestDistance.cxx/.h, VTKMeshHalfEdgeWrapper.h, BinaryHeap.h beyond ShortestPath.cxx and the header start.; The .ui file and icons; SyntheticSkeleton.py lines not cited above.; Whether the upstream cm-rep permission noted in README exists; the catalog revision 'main' was not resolved to a commit, and no CI build or Slicer load test was available.; Whether the qhull 2020.2 git tag and the github.com/qhull repo are reachable.
Questions for the author: Is the cm-rep upstream permission for the SkeletonTool and InflateMedialModel sources documented in writing somewhere in the repo?; Should SkeletonTool use a secure temporary file API instead of tmpnam?; Is PIL guaranteed to be present in the targeted Slicer version?; Can the catalog revision be pinned to a commit rather than 'main'?

