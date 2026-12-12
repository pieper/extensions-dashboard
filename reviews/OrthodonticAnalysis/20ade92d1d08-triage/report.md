# AI review: OrthodonticAnalysis

> **AI-generated review, not yet checked by a maintainer.** Several AI models (listed below) read this extension's source as text; nothing was run. Findings can be wrong. Quotes were checked automatically against the source; anything marked *unverified* may be invented. A Slicer maintainer's verdict, when there is one, is shown on the dashboard.

- Source: https://github.com/OrthodonticAnalysis/SlicerOrthodonticAnalysis at commit `20ade92d1d083da5587a1d3529d89596ff29641b`
- Context: Extensions Index catalog entry
- Panel: triage (Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`), Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`), DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`))
- Reviewed 2026-12-04T11:24:45Z; cost $0.05

## Overall

| Criterion | deepseek | flash-lite | haiku |
|---|---|---|---|
| safety | ok | ok | minor |
| environment | minor | ok | minor |
| packaging | minor | ok | ok |
| license | blocking | concern | blocking |
| soundness | concern | ok | concern |
| utility | minor | ok | minor |
| **overall** | needs fixes | needs fixes | needs fixes |

## What each reviewer says the extension does

- **deepseek**: A 3D Slicer scripted module for orthodontists that computes model-space discrepancy (upper/lower arch), Bolton ratio, and Peck & Peck index from user-placed fiducial landmarks on a dental model, and writes an HTML report with a screenshot to a user-chosen folder.
- **flash-lite**: The OrthodonticAnalysis extension provides tools in 3D Slicer to perform common orthodontic measurements and evaluations, including model space discrepancies, Bolton analysis, and Peck and Peck analysis.
- **haiku**: A 3D Slicer scripted module that computes orthodontic measurements (Superior/Inferior space discrepancy, Bolton, and Peck & Peck ratios) from landmark points placed on a dental model, and writes an HTML report with a screenshot. It is for orthodontic researchers and clinicians using Slicer.

## Disagreements (start here)

### D1. No license file found in the repository
partial; category license; raised by flash-lite, haiku; outcome after cross-examination: **not re-checked**
- **flash-lite** (major, high confidence, quote no quote) no file cited: The repository lacks any license file (such as LICENSE or COPYING), which is required to clearly establish distribution permissions for users and downstream packagers.
  Suggestion: Add a standard open-source license file (e.g., MIT, Apache-2.0) to the repository root.
- **haiku** (blocking, medium confidence, quote no quote) no file cited: The repository listing (root and OrthodonticAnalysis/) has no LICENSE or COPYING file, and a search for license or copyright terms returned no matches. Under the index policy, missing distribution terms block approval. Please add an OSI-style license file to the source repository, or identify the license that already covers it.
  Suggestion: Add a LICENSE file to the source repository and state the license in the README and CMakeLists.

### D2. No license file or license statement anywhere in the repository
single; category license; raised by deepseek; outcome after cross-examination: **not re-checked**
- **deepseek** (blocking, high confidence, quote verified) [`README.md:1`](https://github.com/OrthodonticAnalysis/SlicerOrthodonticAnalysis/blob/20ade92d1d083da5587a1d3529d89596ff29641b/README.md#L1): The repository contains no LICENSE/COPYING file (verified by listing all files) and a case-insensitive search for 'license|copyright|GPL|MIT|Apache|BSD' across all text files returned no matches. Without terms, the extension cannot be redistributed through the Slicer extension catalog or bundled into Slicer packages, so the distribution-permission admission requirement is unmet.
  ```
  # Orthodontic analysis
  
  This is an extension for [3D Slicer](https://www.slicer.org) to perform the most common orthodontic analysis computations: model space discrepancies, Bolton and Peck and Peck.
  ```
  Suggestion: Add a LICENSE file (any OSI-approved or otherwise permissive license is acceptable) and reference it from README.md and the module helpText/acknowledgementText.

### D3. Catalog entry tracks a moving branch and the legacy .s4ext points elsewhere
severity dispute; category packaging; raised by deepseek, haiku; outcome after cross-examination: **not re-checked**
- **deepseek** (info, high confidence, quote verified) [`OrthodonticAnalysis.s4ext:9`](https://github.com/OrthodonticAnalysis/SlicerOrthodonticAnalysis/blob/20ade92d1d083da5587a1d3529d89596ff29641b/OrthodonticAnalysis.s4ext#L9): The .s4ext points at a different repository URL than the catalog entry (https://github.com/OrthodonticAnalysis/SlicerOrthodonticAnalysis), uses category 'Orthodontic' while the module and catalog use 'Orthodontics', and sets the homepage to a YouTube link. The index does not consume .s4ext, so this is informational, but it is confusing for contributors.
  ```
  scmurl https://github.com/OrthodonticAnalysis/orthodontic-analysis-slicer-extension.git
  scmrevision master
  ```
  Suggestion: Update or remove the stale .s4ext so it matches the catalog entry.
- **haiku** (major, medium confidence, quote verified) [`OrthodonticAnalysis.s4ext:9`](https://github.com/OrthodonticAnalysis/SlicerOrthodonticAnalysis/blob/20ade92d1d083da5587a1d3529d89596ff29641b/OrthodonticAnalysis.s4ext#L9): scm_revision is 'master', so the built source can change without a catalog update. The legacy OrthodonticAnalysis.s4ext names a different repository (orthodontic-analysis-slicer-extension.git), a different category (Orthodontic), and a different icon path. This creates inconsistent metadata for maintainers.
  ```
  scmurl https://github.com/OrthodonticAnalysis/orthodontic-analysis-slicer-extension.git
  ```
  Suggestion: Pin scm_revision to a commit hash in the catalog entry, and remove or update the legacy .s4ext file in the source repository.

### D4. Parameter-node observer is re-added inside its own callback, doubling observers on every GUI change
partial; category soundness; raised by deepseek, haiku; outcome after cross-examination: **not re-checked**
- **deepseek** (major, high confidence, quote verified) [`OrthodonticAnalysis/OrthodonticAnalysis.py:273`](https://github.com/OrthodonticAnalysis/SlicerOrthodonticAnalysis/blob/20ade92d1d083da5587a1d3529d89596ff29641b/OrthodonticAnalysis/OrthodonticAnalysis.py#L273): updateGUIFromParameterNode is itself the ModifiedEvent observer registered in setParameterNode (line 231), yet it adds another observer for the same event/callback at line 274 on every invocation. VTK does not de-duplicate observers, so each parameter-node modification triggers k callbacks that each add one more observer, roughly doubling the observer count per interaction. After a few dozen GUI actions (changing analysis type, picking points, editing the report folder) the module's GUI update runs an exponentially growing number of times and Slicer becomes unresponsive; exit() removes only one observer.
  ```
    self.ui.inputPointsSelector.setCurrentNode(self._parameterNode.GetNodeReference("InputPoints"))
    self.addObserver(self._parameterNode, vtk.vtkCommand.ModifiedEvent, self.updateGUIFromParameterNode)
  ```
  Suggestion: Delete line 274; the observer is already managed by setParameterNode/exit.
- **haiku** (minor, medium confidence, quote verified) [`OrthodonticAnalysis/OrthodonticAnalysis.py:273`](https://github.com/OrthodonticAnalysis/SlicerOrthodonticAnalysis/blob/20ade92d1d083da5587a1d3529d89596ff29641b/OrthodonticAnalysis/OrthodonticAnalysis.py#L273): updateGUIFromParameterNode adds the ModifiedEvent observer each time it runs, without removing the previous one. Repeated parameter-node changes therefore call the GUI update more and more times.
  ```
  self.ui.inputPointsSelector.setCurrentNode(self._parameterNode.GetNodeReference("InputPoints"))
        self.addObserver(self._parameterNode, vtk.vtkCommand.ModifiedEvent, self.updateGUIFromParameterNode)
  ```
  Suggestion: Remove the duplicate addObserver, since setParameterNode (line 231) already observes the node.

### D5. onInputPointsModified dereferences a None parameter node when the scene is closed
single; category soundness; raised by deepseek; outcome after cross-examination: **not re-checked**
- **deepseek** (major, high confidence, quote verified) [`OrthodonticAnalysis/OrthodonticAnalysis.py:321`](https://github.com/OrthodonticAnalysis/SlicerOrthodonticAnalysis/blob/20ade92d1d083da5587a1d3529d89596ff29641b/OrthodonticAnalysis/OrthodonticAnalysis.py#L321): onSceneStartClose calls setParameterNode(None) (line 190), and setParameterNode unconditionally calls self.onInputPointsModified() at line 235 after assigning self._parameterNode = None. onInputPointsModified has no None guard, so closing the scene raises AttributeError: 'NoneType' object has no attribute 'GetParameter' and prints a traceback to the Python console every time a scene is closed while the module is loaded.
  ```
    def onInputPointsModified(self, caller=None, event=None):
      analysisType = self._parameterNode.GetParameter("AnalysisType")
      inputPointsNode = self._parameterNode.GetNodeReference("InputPoints")
  ```
  Suggestion: Add 'if self._parameterNode is None: return' at the start of onInputPointsModified, or only call it from setParameterNode when inputParameterNode is not None.

### D6. Rating of soundness
rating dispute; category soundness; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by majority: concern (2 of 3)**
Ratings: deepseek concern, flash-lite ok, haiku concern


## Findings from some reviewers

### Default report folder can be an empty path, producing a root-level output path
minor; soundness; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`OrthodonticAnalysis/OrthodonticAnalysis.py:512`](https://github.com/OrthodonticAnalysis/SlicerOrthodonticAnalysis/blob/20ade92d1d083da5587a1d3529d89596ff29641b/OrthodonticAnalysis/OrthodonticAnalysis.py#L512): slicer.app.defaultScenePath is often empty (no scene saved yet). If it is empty, compute() builds reportFilename as '/OrthodonticAnalysis-<type>-<timestamp>.html' (line 551) and the screenshot path likewise, i.e. it attempts to write into the filesystem root. The failure is caught and shown, but the user gets a confusing permission error instead of being asked for a folder.
  ```
      if not parameterNode.GetParameter("ReportFolder"):
        parameterNode.SetParameter("ReportFolder", slicer.app.defaultScenePath)
  ```
  Suggestion: Fall back to slicer.app.temporaryPath or leave the field empty and keep the Generate button disabled until a writable folder is chosen.

### Module writes single-letter attributes onto the shared slicer module
minor; environment; raised by deepseek, haiku
- **deepseek** (minor, high confidence, quote verified) [`OrthodonticAnalysis/OrthodonticAnalysis.py:131`](https://github.com/OrthodonticAnalysis/SlicerOrthodonticAnalysis/blob/20ade92d1d083da5587a1d3529d89596ff29641b/OrthodonticAnalysis/OrthodonticAnalysis.py#L131): These assignments add generic names 'w' and 't' to the global slicer module object, which is shared by every Slicer module and script. Any other code using slicer.w/slicer.t would collide, and the attributes keep references to widgets that cleanup() removes, so a later access would touch a deleted Qt object. They are not used anywhere else in the module.
  ```
      slicer.w=self.pointListDockWidget
      slicer.t=self.pointListTextBrowser
  ```
  Suggestion: Store the widgets as instance attributes (self.pointListDockWidget / self.pointListTextBrowser, which already exist) and remove the slicer.w/slicer.t assignments.
- **haiku** (minor, medium confidence, quote verified) [`OrthodonticAnalysis/OrthodonticAnalysis.py:131`](https://github.com/OrthodonticAnalysis/SlicerOrthodonticAnalysis/blob/20ade92d1d083da5587a1d3529d89596ff29641b/OrthodonticAnalysis/OrthodonticAnalysis.py#L131): The widget stores its dock widget and text browser as slicer.w and slicer.t. These generic names can clash with other code that uses the slicer namespace.
  ```
  slicer.w=self.pointListDockWidget
        slicer.t=self.pointListTextBrowser
  ```
  Suggestion: Keep these references on the widget instance (self) instead of the global slicer namespace.

### No clinical-use disclaimer or validation reference
minor; utility; raised by haiku
- **haiku** (minor, medium confidence, quote verified) [`OrthodonticAnalysis/OrthodonticAnalysis.py:849`](https://github.com/OrthodonticAnalysis/SlicerOrthodonticAnalysis/blob/20ade92d1d083da5587a1d3529d89596ff29641b/OrthodonticAnalysis/OrthodonticAnalysis.py#L849): The module reports clinical-style discrepancy and Bolton results, but neither the module nor the README says it is research-only or not for diagnosis. The Peck & Peck normal ranges are hard-coded (lines 849-852) with no cited source.
  ```
  <td>32</td>     <td>{3:.2f}%</td>  <td>90-95%</td>        </tr>
  ```
  Suggestion: Add a research-use disclaimer and cite the source of the normal ranges and Bolton ratios.

### Sample data and test data are downloaded from a third-party personal repository
minor; packaging; raised by deepseek, haiku
- **deepseek** (minor, high confidence, quote verified) [`OrthodonticAnalysis/OrthodonticAnalysis.py:64`](https://github.com/OrthodonticAnalysis/SlicerOrthodonticAnalysis/blob/20ade92d1d083da5587a1d3529d89596ff29641b/OrthodonticAnalysis/OrthodonticAnalysis.py#L64): The sample model is hosted in a different GitHub account (lassoan) rather than the extension's own organization, so the extension's sample data and its automated test depend on a repository the maintainers do not control; if that release is deleted or the account changes, sample data loading and the module test break. The pinned SHA256 (line 68) does protect against tampering, so this is a provenance/maintenance issue rather than a code-execution risk.
  ```
      uris="https://github.com/lassoan/SlicerOrthodonticAnalysis/releases/download/TestingData/TeethSurface.vtp",
      fileNames='TeethSurface.vtp',
  ```
  Suggestion: Publish TeethSurface.vtp as a release asset of OrthodonticAnalysis/SlicerOrthodonticAnalysis and update the URL.
- **haiku** (info, high confidence, quote verified) [`OrthodonticAnalysis/OrthodonticAnalysis.py:64`](https://github.com/OrthodonticAnalysis/SlicerOrthodonticAnalysis/blob/20ade92d1d083da5587a1d3529d89596ff29641b/OrthodonticAnalysis/OrthodonticAnalysis.py#L64): The sample dataset is fetched from github.com/lassoan/SlicerOrthodonticAnalysis/releases, which is a different account from the extension author. A SHA256 checksum is verified, so this is a provenance note rather than a defect.
  ```
  uris="https://github.com/lassoan/SlicerOrthodonticAnalysis/releases/download/TestingData/TeethSurface.vtp",
  ```
  Suggestion: Host the sample data under the extension's own organization, or confirm the owner's permission.

### Switching analysis type silently deletes user-placed landmarks
minor; soundness; raised by deepseek, haiku
- **deepseek** (minor, high confidence, quote verified) [`OrthodonticAnalysis/OrthodonticAnalysis.py:365`](https://github.com/OrthodonticAnalysis/SlicerOrthodonticAnalysis/blob/20ade92d1d083da5587a1d3529d89596ff29641b/OrthodonticAnalysis/OrthodonticAnalysis.py#L365): onInputPointsModified runs on every analysis-type change and truncates the markup node to the new analysis's point count. A user who places the 70 points for 'All' and then switches to 'Superior' (27 points) loses 43 landmarks immediately, with no confirmation and no undo prompt; the same happens when switching between Bolton (48) and PeckAndPeck (16).
  ```
      wasModified = inputPointsNode.StartModify()
      while inputPointsNode.GetNumberOfControlPoints() > len(pointNames):
        inputPointsNode.RemoveNthControlPoint(inputPointsNode.GetNumberOfControlPoints()-1)
      inputPointsNode.EndModify(wasModified)
  ```
  Suggestion: Warn the user before truncating, or keep the extra points and only ignore them in the computation.
- **haiku** (minor, high confidence, quote verified) [`OrthodonticAnalysis/OrthodonticAnalysis.py:365`](https://github.com/OrthodonticAnalysis/SlicerOrthodonticAnalysis/blob/20ade92d1d083da5587a1d3529d89596ff29641b/OrthodonticAnalysis/OrthodonticAnalysis.py#L365): When the input Markups node has more points than the analysis expects, onInputPointsModified removes the surplus points without confirmation. A user who reuses a markups node that holds other landmarks loses them.
  ```
  wasModified = inputPointsNode.StartModify()
        while inputPointsNode.GetNumberOfControlPoints() > len(pointNames):
          inputPointsNode.RemoveNthControlPoint(inputPointsNode.GetNumberOfControlPoints()-1)
  ```
  Suggestion: Warn the user before removing points, or leave extra points alone and ignore them.

### Unchecked divisions can raise ZeroDivisionError in Bolton and Peck & Peck analyses
minor; soundness; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`OrthodonticAnalysis/OrthodonticAnalysis.py:760`](https://github.com/OrthodonticAnalysis/SlicerOrthodonticAnalysis/blob/20ade92d1d083da5587a1d3529d89596ff29641b/OrthodonticAnalysis/OrthodonticAnalysis.py#L760): If the user has not placed (or has placed coincident) points, dist_12_sup or dist_6_sup can be 0, and dente42_fl etc. in computePeckAndPeckAnalysis (lines 834-837) can be 0, raising ZeroDivisionError. The error is caught in onApplyButton and shown as 'Failed to compute results', so the user sees a raw exception message rather than a meaningful validation hint.
  ```
      r_bolt_12 = (dist_12_inf/dist_12_sup)*100
      r_bolt_6 = (dist_6_inf/dist_6_sup)*100
  ```
  Suggestion: Validate that the required landmarks are defined and non-degenerate before computing, and report a clear message such as 'Place all required points first'.

### No clinical-use disclaimer or validation statement for the reference norms
info; utility; raised by deepseek
- **deepseek** (info, high confidence, quote verified) [`README.md:11`](https://github.com/OrthodonticAnalysis/SlicerOrthodonticAnalysis/blob/20ade92d1d083da5587a1d3529d89596ff29641b/README.md#L11): The module produces clinical measurements (arch discrepancy, Bolton ratios, Peck & Peck indices) but the README and helpText contain no statement that results are for research/educational use and must be verified by a clinician, and no citation for the 91.3/77.2/90-95% reference values used in the code.
  ```
  Bolton's analysis takes into account two proportional size ratios between the upper and lower arches. The first is based on the sums of mesiodistal diameters of the teeth from the first molars, including the same, totaling 12 teeth per arch. The second is based on the sums of mesiodistal diameters of the teeth from the canines, including the canines, totaling 6 teeth per arch.
  ```
  Suggestion: Add a short disclaimer and cite the source of the reference norms in README.md and the module helpText.


## Reviewer summaries

### DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`): needs fixes
Small, self-contained scripted module with no network transmission, no package installation, and no bundled binaries; it only writes an HTML/PNG report to a user-selected folder. The blocking problem is licensing: the repository contains no LICENSE file and no license statement anywhere (README, CMakeLists, module header), so distribution permission is not established. Soundness has real defects: the parameter-node observer is re-added inside its own callback (doubling observers on every GUI change), onInputPointsModified dereferences a None parameter node when the scene is closed, and switching analysis type silently deletes user-placed landmarks. Non-blocking: `slicer.w`/`slicer.t` global pollution, sample data hosted in a third-party personal repo, and a stale .s4ext.
Not checked: Could not resolve the catalog scm_revision 'master' to the stated commit 20ade92d1d083da5587a1d3529d89596ff29641b (no network access), so the reviewed snapshot is the file set provided, not a verified commit.; Could not verify that the sample-data URL https://github.com/lassoan/SlicerOrthodonticAnalysis/releases/download/TestingData/TeethSurface.vtp is still reachable or that its SHA256 matches the pinned value.; Could not run the module or its test in Slicer, so the observer-accumulation and scene-close crash findings are from code reading, not from execution.; Did not inspect the binary PNG assets (OrthodonticAnalysis.png, OrthodonticAnalysisScreenshot.png, Resources/Icons/*.png) beyond their presence and size.; Could not check the repository's GitHub settings, issue tracker, or commit history for maintenance activity.
Questions for the author: Which license applies to this extension, and can you add a LICENSE file so the catalog can redistribute it?; Is the sample data intentionally hosted in lassoan/SlicerOrthodonticAnalysis, or can it be moved to the extension's own releases?; Should switching analysis type really delete already-placed landmarks, or should extra points be preserved?

### Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`): needs fixes
The OrthodonticAnalysis extension is a well-structured 3D Slicer module implementing standard orthodontic analyses with clean code and sample data integration. However, it is missing a license file in the repository, which is necessary to grant clear distribution permissions.
Not checked: Execution of the Slicer extension build system and tests.; Verification of remote repository license file content if added elsewhere.

### Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`): needs fixes
The module is a plain ScriptedLoadableModule with no network calls, no package installs, and no obvious malicious code. The main concerns are administrative: no LICENSE file appears in the repository listing, so distribution rights are unclear. The catalog pins scm_revision to the moving branch "master", and the legacy OrthodonticAnalysis.s4ext points to a different repository URL. The code also removes user markup points beyond the expected count without warning, and it sets slicer.w and slicer.t globals. There is no clinical-use disclaimer. I did not run the code or fetch the sample data.
Not checked: No LICENSE file was found in the listing, but I could not fetch the upstream repository at commit 20ade92d1d083da5587a1d3529d89596ff29641b to confirm this.; The resource files (icons, UI .ui file) were not read and the UI widget names were not checked against the code.; The sample-data download and checksum were not verified.; The module was not loaded or run in Slicer, and the unit test was not executed.; Bolton and Peck & Peck computations were not checked against published formulas beyond reading the code.

