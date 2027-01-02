# AI review: MedialSkeleton

> **AI-generated review, not yet checked by a maintainer.** Several AI models (listed below) read this extension's source as text; nothing was run. Findings can be wrong. Quotes were checked automatically against the source; anything marked *unverified* may be invented. A Slicer maintainer's verdict, when there is one, is shown on the dashboard.

- Source: https://github.com/JolleyLab/SlicerMedialSkeleton.git at commit `576240e686ee57882cf104f33d950952ba9d6179`
- Context: Extensions Index catalog entry
- Panel: standard (Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`), Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`), DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`), Claude Haiku 5.5, code only (`anthropic/claude-haiku-5.5`))
- Reviewed 2027-01-02T01:58:27Z; cost $0.11

## Overall

| Criterion | deepseek | flash-lite | haiku |
|---|---|---|---|
| safety | minor | ok | minor |
| environment | ok | ok | ok |
| packaging | minor | minor | minor |
| license | ok | ok | ok |
| soundness | concern | ok | minor |
| utility | minor | ok | minor |
| **overall** | needs fixes | no concerns | minor issues |

## What each reviewer says the extension does

- **deepseek**: MedialSkeleton provides three Slicer modules for building medial/skeleton models: a SkeletonTool CLI that computes a Voronoi skeleton from a surface model (via qhull), an InflateMedialModel CLI that inflates a medial surface, and a SyntheticSkeleton scripted module for manually triangulating a skeleton and exporting CM-Rep inputs. It targets researchers doing shape analysis of anatomical surfaces.
- **flash-lite**: MedialSkeleton is a 3D Slicer extension containing C++ CLI modules and Python scripted modules for generating, cleaning, editing, and inflating medial skeletons (such as Voronoi diagrams and synthetic skeletons for CM-Rep models).
- **haiku**: MedialSkeleton is a Slicer extension for building medial (Voronoi) skeletons of surface models via a qhull-based CLI (SkeletonTool), creating synthetic skeleton templates by hand-triangulating points (SyntheticSkeleton), and inflating a medial model (InflateMedialModel). It is aimed at researchers preparing CM-Rep medial templates.

## Automatic checks (no AI; no vote removes these)

- **check**: Build downloads without a checksum or pinned version (branch, not a commit or release), [`SuperBuild/External_qhull.cmake:39`](https://github.com/JolleyLab/SlicerMedialSkeleton/blob/576240e686ee57882cf104f33d950952ba9d6179/SuperBuild/External_qhull.cmake#L39): `ExternalProject_Add(... GIT_TAG ${${SUPERBUILD_TOPLEVEL_PROJECT}_${proj}_GIT_TAG} ...)`
- **note**: Git submodules, [`.gitmodules`](https://github.com/JolleyLab/SlicerMedialSkeleton/blob/576240e686ee57882cf104f33d950952ba9d6179/.gitmodules)
- **note**: Code files no reviewer read (1 of 16 code files), [`CTestConfig.cmake`](https://github.com/JolleyLab/SlicerMedialSkeleton/blob/576240e686ee57882cf104f33d950952ba9d6179/CTestConfig.cmake): `CTestConfig.cmake`

## Disagreements (start here)

### D1. Save and Preview abort with a traceback when optional nodes are missing
single; category soundness; raised by deepseek; outcome after cross-examination: **real, minor (3 of 3)**
- **deepseek** (major, high confidence, quote verified) [`SyntheticSkeleton/SyntheticSkeleton.py:979`](https://github.com/JolleyLab/SlicerMedialSkeleton/blob/576240e686ee57882cf104f33d950952ba9d6179/SyntheticSkeleton/SyntheticSkeleton.py#L979): createInflatedModel() returns None on any exception (lines 1043-1045), and save() then calls inflatedModel.GetName() on None, so the whole save aborts after some files were already written. Similarly saveCMRepFile() (line 1004) calls self.outputModel.GetName() without a None check, and updatePreview() (line 736) calls dispNode.GetActiveScalarArray().GetName() which raises when no scalar array is active. Users see a Python traceback instead of an error message and are left with a partially written output directory.
  ```
      if slicer.util.toBool(self.parameterNode.GetParameter(PARAM_GRID_MODEL_INFLATE)) is True:
        inflatedModel = self.createInflatedModel()
        saveModel(inflatedModel, str(Path(outputDirectory) / f"{inflatedModel.GetName()}.vtk"), useRAS=useRAS)
        slicer.mrmlScene.RemoveNode(inflatedModel)
  ```
  Suggestion: Guard each step (return early or report with slicer.util.errorDisplay when the model is None) and wrap save() in slicer.util.tryWithErrorDisplay so failures are reported to the user.
- haiku on re-check: **rating minor**: Verified in SyntheticSkeleton/SyntheticSkeleton.py:979-982 and 1029-1045. createInflatedModel() returns None on any exception (1043-1045, with only logging.debug), so line 981 `inflatedModel.GetName()` raises AttributeError. saveCMRepFile() at line 1004 calls `self.outputModel.GetName()` with no None check, and save() calls it unconditionally at line 972. updatePreview() at lines 736-737 calls `dispNode.GetActiveScalarArray().GetName()` with no guard. The failure is a traceback, and files written earlier in save() stay on disk. Nothing the user owns is deleted or overwritten, and the failure is not silent. That makes it a real soundness defect, but deepseek's 'major' is high. I rate it minor. The deepseek claim that the partial output directory is left behind is accurate.
- flash-lite on re-check: **real: yes, major**: SyntheticSkeleton/SyntheticSkeleton.py lines 979-982, 1002-1005, 735-736 show missing None/null checks on createInflatedModel, self.outputModel, and GetActiveScalarArray().
- deepseek on re-check: **real: yes, minor**: Verified unguarded None paths. SyntheticSkeleton/SyntheticSkeleton.py:1030-1045 wraps createInflatedModel in try/except that returns None ('except Exception as exc: logging.debug(exc) / return None'), and save() at 979-982 then uses the result directly: 'inflatedModel = self.createInflatedModel()' followed by 'saveModel(inflatedModel, str(Path(outputDirectory) / f"{inflatedModel.GetName()}.vtk"), useRAS=useRAS)' -> AttributeError when the CLI run or inputModel lookup fails. saveCMRepFile() line 1004 'modelName = self.outputModel.GetName()' has no None check, while the neighbouring saveTriangulatedMesh (996-998) does guard ('if outputModel is None: return'), so the module's own convention shows the check is expected. updatePreview (733-739) does 'dispNode = outputModel.GetDisplayNode()' then 'arrayName = dispNode.GetActiveScalarArray().GetName()' with no None check on either. So the behaviour is real: a Python traceback in Save/Preview instead of a user-facing error, after saveTriangulatedMesh/saveAffixVTKFile already wrote files into the user-chosen output directory. I rate it minor rather than major: it is an ordinary error-handling bug in the module's own outputs (no user data ou

### D2. SkeletonTool CLI uses tmpnam() and fopen("/dev/null"), so it cannot run on Windows
partial; category soundness; raised by deepseek, haiku; outcome after cross-examination: **real, major (3 of 3)**
- **deepseek** (major, high confidence, quote verified) [`SkeletonTool/SkeletonTool.cxx:103`](https://github.com/JolleyLab/SlicerMedialSkeleton/blob/576240e686ee57882cf104f33d950952ba9d6179/SkeletonTool/SkeletonTool.cxx#L103): The CLI writes its qhull Voronoi output to a path from tmpnam() and opens the literal path "/dev/null" for qhull's error stream. On Windows neither exists: fopen("/dev/null","w") returns NULL, which is then passed to qh_zero()/qh_new_qhull() as the error FILE*, and the temp path is not a valid Windows path. The module is built for all platforms by the extension factory, so Windows users get a crash or a failed run of the SkeletonTool module, which the SyntheticSkeleton GUI embeds as its first tab.
  ```
    char *fnPoints = tmpnam(NULL);
    string fnVoronoiOutput = string(fnPoints) + "_voronoi.txt";
    cout << fnVoronoiOutput.c_str() << endl;
    FILE *output = fopen(fnVoronoiOutput.c_str(), "w");
  
    // https://github.com/ros-planning/geometric_shapes/blob/3c23af045de12eee725205f3e9e1c42aa1d53dc8/src/bodies.cpp#L934-L941
  ```
  Suggestion: Use a Slicer/ITK temp directory (e.g. a path under the CLI's temp folder or vtkTemporaryFile / itksys::SystemTools::GetTempDirectory) and open the null stream with a portable approach (fopen("NUL" on Windows, or pass NULL where qhull accepts it).
- **haiku** (minor, medium confidence, quote verified) [`SkeletonTool/SkeletonTool.cxx:103`](https://github.com/JolleyLab/SlicerMedialSkeleton/blob/576240e686ee57882cf104f33d950952ba9d6179/SkeletonTool/SkeletonTool.cxx#L103): tmpnam() is predictable and racy. On a shared machine, another local user could pre-create a symlink at that path, causing the qhull output to overwrite a file the running user owns. This needs a local attacker and a race, so it is low likelihood. It looks like a legacy mistake rather than deliberate behavior.
  ```
  char *fnPoints = tmpnam(NULL);
    string fnVoronoiOutput = string(fnPoints) + "_voronoi.txt";
    cout << fnVoronoiOutput.c_str() << endl;
    FILE *output = fopen(fnVoronoiOutput.c_str(), "w");
  ```
  Suggestion: Use mkstemp() or tmpfile(), or create the file in a private directory. Also check the return value of fopen.
- haiku on re-check: **rating minor**: Verified in SkeletonTool/SkeletonTool.cxx:102-109: `char *fnPoints = tmpnam(NULL);`, `FILE *output = fopen(fnVoronoiOutput.c_str(), "w");`, and `static FILE* null = fopen("/dev/null", "w");`. SkeletonTool/CMakeLists.txt:14 and 39-40 show it is built unconditionally with find_package(Qhull) and qhullstatic_r, and CMakeLists.txt:38 adds it for all platforms. The Windows portability problem is real. On Windows, fopen("/dev/null") returns NULL, and tmpnam() returns a path that may not be writable. I did not verify qhull's handling of a NULL FILE*, so the exact failure mode (crash or clean error) is unsure. Since the CLI is embedded as the first tab of SyntheticSkeleton (SyntheticSkeleton.py:159-162), a Windows failure is a real functional break, but it is a portability bug, not a safety issue. I rate the criterion minor on this item alone.
- flash-lite on re-check: **real: yes, major**: SkeletonTool/SkeletonTool.cxx lines 102-109 uses tmpnam() and /dev/null which are not portable to Windows.
- deepseek on re-check: **real: yes, major**: Verified in SkeletonTool/SkeletonTool.cxx:103-109: 'char *fnPoints = tmpnam(NULL);' then 'FILE *output = fopen(fnVoronoiOutput.c_str(), "w");' and 'static FILE* null = fopen("/dev/null", "w");', which is passed to qhull as 'qh_zero(qh, null);' (118) and 'qh_new_qhull(qh, 3, num_points, points_3D.data(), false, qhull_cmd, output, null);' (119). On Windows fopen("/dev/null",...) returns NULL and tmpnam's path is not a usable file path, so the qhull error FILE* and the Voronoi output FILE* can both be NULL/failed and the run fails or crashes. That is a real platform-portability defect and the item's primary impact; I rate it major (the CLI is unusable on a supported platform) rather than blocking, since it breaks functionality, not user data or security. Regarding haiku's tmpnam race sub-claim: the code does use the predictable name with fopen(...,"w"), so a local attacker-created symlink could redirect the write, but that requires a local attacker and a race window; that part is minor and looks like legacy code copied from geometric_shapes (the comment at 108 cites it), not deliberate. I could not check SkeletonTool/CMakeLists.txt or the extension factory to confirm the CLI is built 

### D3. Triangle-label node references are indexed with the point-label count
single; category soundness; raised by deepseek; outcome after cross-examination: **real, major (3 of 3)**
- **deepseek** (major, high confidence, quote verified) [`SyntheticSkeleton/SyntheticSkeletonLib/SkeletonModel.py:345`](https://github.com/JolleyLab/SlicerMedialSkeleton/blob/576240e686ee57882cf104f33d950952ba9d6179/SyntheticSkeleton/SyntheticSkeletonLib/SkeletonModel.py#L345): The reference index for a new triangle label is computed from len(self.pointLabels) instead of len(self.triangleLabels). With two point lists and one triangle label, the label is stored at index 2, leaving gaps; updateTriangleLabels() (line 391-397) iterates GetNumberOfNodeReferences and can then miss labels or create duplicates, so triangle labels are lost or duplicated after saving and reloading a scene, and triangles referencing them break.
  ```
      self.triangleLabels.append(TriangleLabel(scriptedNode))
      scriptedNode.SetAttribute("SyntheticSkeleton", self.syntheticSkeletonNode.GetID())
      self.syntheticSkeletonNode.SetNthNodeReferenceID(ATTR_TRIANGLE_LABELS, len(self.pointLabels), scriptedNode.GetID())
  ```
  Suggestion: Use len(self.triangleLabels) as the reference index, matching addPointLabel which uses len(self.pointLabels).
- haiku on re-check: **rating concern**: Verified in SyntheticSkeleton/SyntheticSkeletonLib/SkeletonModel.py:345-347: `self.triangleLabels.append(TriangleLabel(scriptedNode))` then `self.syntheticSkeletonNode.SetNthNodeReferenceID(ATTR_TRIANGLE_LABELS, len(self.pointLabels), scriptedNode.GetID())`. The index uses len(self.pointLabels) instead of len(self.triangleLabels). This is a clear copy or logic error. It can leave gaps in the ATTR_TRIANGLE_LABELS reference list, and updateTriangleLabels() at lines 391-397 iterates by reference index and calls findTriangleLabel on whatever is stored there, so reloaded labels can be missed or mis-associated. It is a real persistence bug that affects ordinary use with point lists present. I rate it major. I did not test VTK's gap-filling behavior, so the exact symptom after reload is unsure.
- flash-lite on re-check: **real: yes, major**: SyntheticSkeleton/SyntheticSkeletonLib/SkeletonModel.py lines 345-347 uses len(self.pointLabels) instead of len(self.triangleLabels) when setting node reference ID for triangle labels.
- deepseek on re-check: **real: yes, major**: Verified SyntheticSkeleton/SyntheticSkeletonLib/SkeletonModel.py:345-347: 'self.triangleLabels.append(TriangleLabel(scriptedNode))' then 'self.syntheticSkeletonNode.SetNthNodeReferenceID(ATTR_TRIANGLE_LABELS, len(self.pointLabels), scriptedNode.GetID())' — the index comes from len(self.pointLabels), not len(self.triangleLabels). Compare the sibling code paths which index with their own list (line 196 for ATTR_POINT_LABELS, line 302 for ATTR_POINTS, line 458 for ATTR_TRIANGLES), so this is an inconsistency/typo, not intended design. Consequence: when the number of point lists is smaller than the number of triangle labels (e.g. zero or one point list and two label nodes), the computed index collides with an already-used reference slot, so SetNthNodeReferenceID overwrites rather than appends; updateTriangleLabels() (391-397) rebuilds state only from 'GetNumberOfNodeReferences(ATTR_TRIANGLE_LABELS)', so the overwritten label reference is lost when the scene is saved and reloaded, and triangles whose triangleLabel points at the missing label render without that label. This is real user-work loss on reload in a plausible configuration, hence major; it is not a safety issue (no path outsi

### D4. Rating of soundness
rating dispute; category soundness; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled: concern (concern, concern, concern)**
Ratings: deepseek concern, flash-lite ok, haiku minor
- haiku on re-check: **rating concern**: Soundness rating: deepseek said concern, flash-lite said ok, haiku said minor. Verified real soundness defects: D3 (SkeletonModel.py:347, a persistence index bug, major), D1 (SyntheticSkeleton.py:979-982 and 1004, 736, unguarded None and AttributeError paths, minor), and D2 (SkeletonTool.cxx:103-109, Windows portability, minor to major). Ordinary bugs are rated minor or concern under the rubric. A major-level persistence bug and several crash paths support 'concern', not 'ok' or 'minor'. My rating is concern.
- flash-lite on re-check: **rating concern**: Multiple soundness bugs (D1, D2, D3) cause exceptions/tracebacks or platform failures, justifying a concern rating.
- deepseek on re-check: **rating concern**: I inspected SyntheticSkeleton/SyntheticSkeleton.py (save/createInflatedModel/createSubdivideMesh/updatePreview, 962-1086) and SyntheticSkeleton/SyntheticSkeletonLib/SkeletonModel.py (reference indexing, update*/add*/remove* paths). Three verified defects support 'concern': unguarded None in save()/saveCMRepFile()/updatePreview() (SyntheticSkeleton.py:979-982, 1004, 736), the wrong reference index at SkeletonModel.py:347, and the non-portable tmpnam()/fopen("/dev/null") in SkeletonTool/SkeletonTool.cxx:103-109. None of these is a safety or loading-blocker, and the module otherwise follows ScriptedLoadableModule conventions (logic/test classes, parameter node defaults, GUI work done through slicer.cli.run), so 'concern' rather than 'blocking' or 'minor' matches the findings. I did not inspect the full GUI wiring, the CMake install lists, or the plugin file, so the rating is based on the code paths I read.


## Findings from some reviewers

### CLI XMLs contain a stray '>' after the output geometry element
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`SkeletonTool/SkeletonTool.xml:69`](https://github.com/JolleyLab/SlicerMedialSkeleton/blob/576240e686ee57882cf104f33d950952ba9d6179/SkeletonTool/SkeletonTool.xml#L69): The same typo appears in InflateMedialModel/InflateMedialModel.xml:29. The extra '>' becomes text content of the geometry element; depending on the SlicerExecutionModel parser this either produces a spurious character in the parameter description or a parse warning, and it is clearly unintended.
  ```
      <geometry type="model" reference="inputSurface">>
  ```
  Suggestion: Remove the trailing '>'.

### CLI XMLs still carry template placeholders and an undefined include directory
minor; packaging; raised by deepseek, haiku
- **deepseek** (minor, high confidence, quote verified) [`SkeletonTool/SkeletonTool.xml:7`](https://github.com/JolleyLab/SlicerMedialSkeleton/blob/576240e686ee57882cf104f33d950952ba9d6179/SkeletonTool/SkeletonTool.xml#L7): Both CLI modules point their documentation URL at https://github.com/username/project and carry the template acknowledgement 'NIH grant NXNNXXNNNNNN-NNXN', so users clicking Help land on a non-existent page. Separately, SkeletonTool/CMakeLists.txt:16 includes ${CMREP_SOURCE_DIR}/src/dijkstra, a variable that is never defined in this repository, which is dead configuration.
  ```
      <documentation-url>https://github.com/username/project</documentation-url>
      <license>Slicer</license>
      <contributor>Nicolas Vergnat (PICSL), Christian Herz (CHOP), Andras Lasso (PerkLab, Queen's), Matthew Jolley (CHOP/UPenn), Paul Yushkevich (PICSL), Alison Pouch (PICSL)</contributor>
      <acknowledgements>This work was partially funded by NIH grant NXNNXXNNNNNN-NNXN</acknowledgements>
  ```
  Suggestion: Point documentation-url at the extension README and remove the placeholder acknowledgement and the undefined include directory.
- **haiku** (minor, high confidence, quote verified) [`SkeletonTool/SkeletonTool.xml:7`](https://github.com/JolleyLab/SlicerMedialSkeleton/blob/576240e686ee57882cf104f33d950952ba9d6179/SkeletonTool/SkeletonTool.xml#L7): The CLI help links to a placeholder URL, and the acknowledgement contains a template string (NXNNXXNNNNNN-NNXN). SyntheticSkeleton.py also has a "TODO: replace with organization, grant and thanks" acknowledgementText. These are user-facing errors in the Slicer module help.
  ```
  <documentation-url>https://github.com/username/project</documentation-url>
      <license>Slicer</license>
  ```
  Suggestion: Point documentation-url at the extension docs and remove the placeholder grant text.

### Catalog entry uses a moving branch for scm_revision
minor; packaging; raised by flash-lite, haiku; **quote not found in source**
- **flash-lite** (minor, high confidence, quote file not found) [`MedialSkeleton.json:1`](https://github.com/JolleyLab/SlicerMedialSkeleton/blob/576240e686ee57882cf104f33d950952ba9d6179/MedialSkeleton.json#L1): The catalog entry specifies scm_revision as 'main' instead of a pinned commit hash or release tag. Slicer extension catalog entries should pin a specific commit hash (or tag) rather than a moving branch name to ensure reproducible builds and predictable extension updates.
  ```
    "build_dependencies": [],
    "build_subdirectory": "inner-build",
    "category": "Shape Analysis",
    "scm_revision": "main",
    "scm_url": "https://github.com/JolleyLab/SlicerMedialSkeleton.git",
    "tier": 3
  ```
  Suggestion: Pin scm_revision to the exact commit hash (e.g. 576240e686ee57882cf104f33d950952ba9d6179) instead of 'main'.
- **haiku** (minor, medium confidence, quote file not found) [`MedialSkeleton.json:1`](https://github.com/JolleyLab/SlicerMedialSkeleton/blob/576240e686ee57882cf104f33d950952ba9d6179/MedialSkeleton.json#L1): The entry follows a moving branch, so the built code can change without a catalog update. The prompt gives commit 576240e686ee57882cf104f33d950952ba9d6179 as the reviewed source, but the entry does not record it. I could not resolve the branch to a commit, so the exact reviewed revision is unverified.
  ```
  "scm_revision": "main",
  ```
  Suggestion: Pin scm_revision to the reviewed commit hash, or confirm that branch-tracking is intended.

### Existing output files are silently overwritten in the user-chosen folder
minor; soundness; raised by haiku
- **haiku** (minor, medium confidence, quote verified) [`SyntheticSkeleton/SyntheticSkeleton.py:1000`](https://github.com/JolleyLab/SlicerMedialSkeleton/blob/576240e686ee57882cf104f33d950952ba9d6179/SyntheticSkeleton/SyntheticSkeleton.py#L1000): save() writes <name>.vtk, <name>.cmrep, and *Affix.vtk into the output directory with no overwrite check. A user who saves twice into the same folder loses the earlier files. Because the folder is user-chosen, this is a usability issue and does not rise to a safety block.
  ```
  saveModel(outputModel, str(Path(outputDirectory) / f"{outputModel.GetName()}.vtk"), useRAS=useRAS)
  ```
  Suggestion: Warn before overwriting existing files, or use unique names.

### Fixed-name helper node is looked up and its control points cleared
minor; soundness; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`SyntheticSkeleton/SyntheticSkeleton.py:868`](https://github.com/JolleyLab/SlicerMedialSkeleton/blob/576240e686ee57882cf104f33d950952ba9d6179/SyntheticSkeleton/SyntheticSkeleton.py#L868): The module finds a node by the generic name "TriangleSelectionHelperNode" and calls RemoveAllControlPoints() on it. If a user (or a loaded scene) already has a markups node with that name, its control points are silently deleted. The node is also removed from the scene at line 900, so a user's node with that name would be destroyed.
  ```
      fiducialNodeName = "TriangleSelectionHelperNode"
      try:
        pointListNode = slicer.util.getNode(fiducialNodeName)  # points selected at position specified by this markups point list node
        pointListNode.RemoveAllControlPoints()
  ```
  Suggestion: Keep a reference to the helper node created by the module (e.g. in the parameter node) instead of looking it up by name, and only delete nodes the module created.

### Insecure temporary file creation in the SkeletonTool CLI
minor; safety; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`SkeletonTool/SkeletonTool.cxx:103`](https://github.com/JolleyLab/SlicerMedialSkeleton/blob/576240e686ee57882cf104f33d950952ba9d6179/SkeletonTool/SkeletonTool.cxx#L103): tmpnam() returns a name that is not reserved, and the file is then created with fopen in the shared temp directory. On a multi-user machine another local user can pre-create or symlink that path, so the CLI can be made to overwrite an arbitrary file writable by the Slicer user. The impact is limited (the CLI runs locally with the user's own privileges and the file is removed afterwards), but the pattern is unsafe.
  ```
    char *fnPoints = tmpnam(NULL);
    string fnVoronoiOutput = string(fnPoints) + "_voronoi.txt";
    cout << fnVoronoiOutput.c_str() << endl;
    FILE *output = fopen(fnVoronoiOutput.c_str(), "w");
  ```
  Suggestion: Create the temporary file with mkstemp()/itksys::SystemTools::GetTempDirectory plus a unique name, or keep the qhull output in memory.

### Module reads point-label indices from file data without bounds checks
minor; soundness; raised by haiku
- **haiku** (minor, medium confidence, quote verified) [`SyntheticSkeleton/SyntheticSkeletonLib/CustomData.py:66`](https://github.com/JolleyLab/SlicerMedialSkeleton/blob/576240e686ee57882cf104f33d950952ba9d6179/SyntheticSkeleton/SyntheticSkeletonLib/CustomData.py#L66): A malformed or hand-edited VTK file with an out-of-range index raises IndexError inside the module load path. The error is not caught with a user-facing message, and the scene can be left partially populated. This is a robustness issue, not an exploit path.
  ```
  pointLabel = self.skeletonModel.pointLabels[int(ptsDBL.GetValue(i + 6))]
  ```
  Suggestion: Validate indices and report a clear error with tryWithErrorDisplay.

### Only test is a stub; no sample data or tutorial
minor; utility; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`SyntheticSkeleton/SyntheticSkeleton.py:1130`](https://github.com/JolleyLab/SlicerMedialSkeleton/blob/576240e686ee57882cf104f33d950952ba9d6179/SyntheticSkeleton/SyntheticSkeleton.py#L1130): The registered unittest (SyntheticSkeleton/CMakeLists.txt:40) only displays 'Test passed', so CI gives no coverage of the skeleton generation, triangle constraints or save/load round-trip. Combined with the absence of sample data or a step-by-step tutorial in README.md, users have no way to verify the module works on their data before using it on study images.
  ```
    def test_SyntheticSkeleton1(self):
  
      self.delayDisplay('Test passed')
  ```
  Suggestion: Add a test that loads a small sample surface, creates points and a triangle, saves, reloads and checks the round-trip, and ship a small sample dataset.

### Qhull is fetched from GitHub by a mutable tag with no commit pin
minor; packaging; raised by deepseek, haiku
- **deepseek** (info, high confidence, quote verified) [`SuperBuild/External_qhull.cmake:23`](https://github.com/JolleyLab/SlicerMedialSkeleton/blob/576240e686ee57882cf104f33d950952ba9d6179/SuperBuild/External_qhull.cmake#L23): The automatic check flags a build download without a checksum. Here the tag is the qhull release tag 2020.2 from the official qhull/qhull repository, which is the standard Slicer superbuild pattern (the same approach is used by Slicer itself). It is not a moving branch, so this looks like a harmless, conventional choice rather than a supply-chain problem; pinning the commit hash would still be more reproducible.
  ```
    ExternalProject_SetIfNotDefined(
      ${SUPERBUILD_TOPLEVEL_PROJECT}_${proj}_GIT_TAG
      "2020.2"
      QUIET
      )
  ```
  Suggestion: Optionally pin the commit hash corresponding to the 2020.2 tag.
- **haiku** (minor, medium confidence, quote verified) [`SuperBuild/External_qhull.cmake:23`](https://github.com/JolleyLab/SlicerMedialSkeleton/blob/576240e686ee57882cf104f33d950952ba9d6179/SuperBuild/External_qhull.cmake#L23): The build clones qhull from github.com at a tag, not a commit hash, so the fetched content could change if the tag is moved. The upstream project is the official qhull repository, so this is a reproducibility and supply-chain hygiene issue, not evidence of tampering.
  ```
  ExternalProject_SetIfNotDefined(
        ${SUPERBUILD_TOPLEVEL_PROJECT}_${proj}_GIT_TAG
        "2020.2"
        QUIET
        )
  ```
  Suggestion: Pin GIT_TAG to the commit hash behind 2020.2. The automated check flagged this line; I judge it a harmless mistake.

### Unused 610 KB macOS icon committed to the repository
minor; packaging; raised by deepseek
- **deepseek** (minor, medium confidence, quote no quote) [`SyntheticSkeleton/Resources/Icons/qt5app.icns:1`](https://github.com/JolleyLab/SlicerMedialSkeleton/blob/576240e686ee57882cf104f33d950952ba9d6179/SyntheticSkeleton/Resources/Icons/qt5app.icns#L1): SyntheticSkeleton/Resources/Icons/qt5app.icns (610357 bytes) is not referenced by SyntheticSkeleton/CMakeLists.txt:16-25 nor by any source file, so it is dead weight in the extension package. It is not a functional defect, but binary assets that are not used should not be shipped.
  Suggestion: Delete the file or add it to the module resources if it is intended to be used.

### Optional cross-module dependency not declared in module metadata
info; environment; raised by haiku
- **haiku** (info, low confidence, quote verified) [`SyntheticSkeleton/SyntheticSkeleton.py:24`](https://github.com/JolleyLab/SlicerMedialSkeleton/blob/576240e686ee57882cf104f33d950952ba9d6179/SyntheticSkeleton/SyntheticSkeleton.py#L24): Lines 159-165 use slicer.modules.skeletontool if present and otherwise log a warning. The CLI lives in the same extension, so this is a minor packaging inconsistency and has no environment impact.
  ```
  self.parent.categories = ["Skeletonization"]
      self.parent.dependencies = []
  ```
  Suggestion: Clarify that SkeletonTool is bundled, or declare the dependency.

### Research-only and no-clinical-use terms in bundled license
info; license; raised by haiku
- **haiku** (info, high confidence, quote verified) [`License.txt:147`](https://github.com/JolleyLab/SlicerMedialSkeleton/blob/576240e686ee57882cf104f33d950952ba9d6179/License.txt#L147): These are standard Slicer terms and do not prohibit distribution. Users should be told that the tools are research-only, and the extension's help text should say so.
  ```
  The Software has been designed for research purposes only and has
      not been reviewed or approved by the Food and Drug Administration
      or by any other agency. YOU ACKNOWLEDGE AND AGREE THAT CLINICAL
      APPLICATIONS ARE NEITHER RECOMMENDED NOR ADVISED.
  ```
  Suggestion: Add a research-use disclaimer to the module help text.


## Reviewer summaries

### DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`): needs fixes
No malicious or concealed behavior: no network access, telemetry, pip installs, eval/pickle, or reviewer-directed text; the only download is qhull built by the superbuild from a GitHub release tag. Licensing is the Slicer BSD text plus a README statement of permission for the cm-rep-derived sources. The main problems are soundness: the SkeletonTool CLI uses tmpnam and fopen("/dev/null") (fails on Windows), triangle-label node references are indexed with the point-label count, and several save/preview paths dereference None and abort with a traceback. Packaging is essentially fine (inner-build matches, all Python files installed); the CLI XMLs contain a stray '>' and placeholder documentation URLs. Recommend fixes before merge.
Not checked: Could not resolve the catalog scm_revision: the entry pins scm_revision "main" while the review was given commit 576240e686ee57882cf104f33d950952ba9d6179; I reviewed the file contents supplied for that commit and did not verify the repository state at the tip of main.; Did not build the extension or run the CLI modules, so the qhull/qhullcpp linkage, the VTK 9 compatibility of the dijkstra code and the Windows behaviour of SkeletonTool are inferred from source reading only.; Did not inspect the binary assets (PNG screenshots, icons, .icns) beyond their sizes, nor the full 60 KB SyntheticSkeleton.ui beyond the widget names referenced from Python.; Did not verify the upstream cm-rep license terms beyond the README statement that the author granted permission to redistribute the derived sources under the Slicer BSD license.; Did not read SkeletonTool/dijkstra/VTKMeshShortestDistance.h, VTKMeshHalfEdgeWrapper.h beyond line 60, or ShortestPath.h beyond line 60 in full detail.
Questions for the author: The catalog entry pins scm_revision "main" while this review covers commit 576240e6. Is the intent to track main, and if so can the reviewed commit be recorded?; SkeletonTool opens "/dev/null" and uses tmpnam(); is the module expected to work on Windows, and if not should it be hidden there?; Should the triangle-label reference index use len(self.triangleLabels) rather than len(self.pointLabels) in SkeletonModel.addTriangleLabel?; Can a small sample surface model and a real round-trip test be added so users and CI can validate the workflow?

### Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`): no concerns
The MedialSkeleton extension for 3D Slicer is well-designed, providing C++ CLI modules (SkeletonTool and InflateMedialModel) and a Python scripted module (SyntheticSkeleton) for shape analysis and medial skeletonization. Inspection of the source code, CMake scripts, license terms, and UI logic reveals no security concerns, side effects on Slicer's shared Python environment, or unsafe file operations. All included third-party code and licensing terms are clearly documented under the Slicer BSD license. The only minor defect is that the catalog entry uses the moving branch name 'main' for `scm_revision` instead of a pinned commit hash.

🟢 Recommend merge
Not checked: The exact remote repository tags and compilation across all target platforms (Windows, macOS, Linux) without local environment execution.

### Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`): minor issues
I found no malicious or concealed behavior, no network transmission, no pip or Python environment changes, and no unsafe deserialization in the files I read. The main issues are minor: the qhull dependency is fetched from GitHub by a mutable tag, SkeletonTool uses the insecure tmpnam() for a temporary file, the catalog tracks the branch `main` rather than a commit, and documentation and acknowledgement fields still contain placeholders. The catalog entry is consistent with the CMake layout (build_subdirectory inner-build, EXTENSION_DEPENDS NA, and build_dependencies empty). The bundled Slicer BSD-style license permits distribution but carries research-only and no-clinical-use terms. Not all C++ sources were read, so this review is partial.
Not checked: Full contents of SkeletonTool/dijkstra/*.h and .cxx, InflateMedialModel/InflateMedialModel.cxx, and InflateMedialModel.xml were not read, so memory safety and logic in those C++ sources are not verified.; The scm_revision "main" could not be resolved. I did not confirm that commit 576240e matches the branch, and I did not fetch the upstream source.; CI build results, Slicer version compatibility, and the qhull 2020.2 tag contents were not checked.; The SyntheticSkeleton UI file, icons, and screenshots were not inspected beyond their file names.; The automatic check on External_qhull.cmake was reviewed by reading the file; the build was not run.
Questions for the author: Can scm_revision be pinned to a commit hash, and can the qhull GIT_TAG be pinned to a commit?; Is SkeletonTool's tmpnam() usage intended to be replaced with a safer temporary-file call?; Can the placeholder documentation-url, acknowledgements, and TODO text be replaced before release?

