# AI review: CurveMaker

> **AI-generated review, not yet checked by a maintainer.** Several AI models (listed below) read this extension's source as text; nothing was run. Findings can be wrong. Quotes were checked automatically against the source; anything marked *unverified* may be invented. A Slicer maintainer's verdict, when there is one, is shown on the dashboard.

- Source: https://github.com/tokjun/CurveMaker at commit `32e2b08ae427074f0d4c98261d53857c9962382f`
- Context: Extensions Index catalog entry
- Panel: full (Claude Sonnet 5.5 (`anthropic/claude-sonnet-5.5`), GPT-6.1 Terra (`openai/gpt-6.1-terra`), Gemini 4 Argon (`google/gemini-4-argon`))
- Reviewed 2026-12-04T11:20:04Z; cost $0.47

## Overall

| Criterion | claude | gemini | gpt |
|---|---|---|---|
| safety | ok | ok | ok |
| environment | ok | ok | ok |
| packaging | minor | minor | unknown |
| license | blocking | blocking | blocking |
| soundness | concern | minor | concern |
| utility | minor | minor | minor |
| **overall** | needs fixes | needs fixes | needs fixes |

## What each reviewer says the extension does

- **claude**: CurveMaker is a scripted Slicer module that builds a tube model through the control points of a Markups fiducial list. It offers optional cardinal-spline interpolation and a closed-loop (ring) mode. It also reports curve length, curvature, and point-to-curve distances.
- **gemini**: CurveMaker is a scripted 3D Slicer module that generates a 3D tube model connecting a list of fiducial markup points using linear or cardinal spline interpolation (open or closed ring). It also computes curve length, point-to-curve distances from a target fiducial list, and point-by-point curvature visualization.
- **gpt**: CurveMaker generates a tubular 3D curve model from Slicer fiducial points. It also provides curve length, curvature, and distances to target fiducials for Slicer users.

## Disagreements (start here)

### D1. Missing license file or licensing terms in repository
partial; category license; raised by gemini, gpt; outcome after cross-examination: **real, blocking (3 of 3)**
- **gemini** (blocking, high confidence, quote verified) [`README.md:1`](https://github.com/tokjun/CurveMaker/blob/32e2b08ae427074f0d4c98261d53857c9962382f/README.md#L1): The repository contains no LICENSE file and no license headers or redistribution terms in README.md, CMakeLists.txt, or CurveMaker/CurveMaker.py. Without an explicit license, permission to distribute the extension is unclear.
  ```
  CurveMaker
  ==========
  
  3D Slicer scripted module to generage a curve from a list of fiducials.
  ```
  Suggestion: Add a LICENSE file (for example BSD-2-Clause, MIT, or Apache-2.0) to the repository root stating the distribution terms.
- **gpt** (blocking, high confidence, quote verified) [`README.md:1`](https://github.com/tokjun/CurveMaker/blob/32e2b08ae427074f0d4c98261d53857c9962382f/README.md#L1): The complete available file tree has no license file, and the text search found no license or copyright terms. Neither this README nor the inspected source supplies permission to redistribute the extension or its bundled icon.
  ```
  CurveMaker
  ==========
  
  3D Slicer scripted module to generage a curve from a list of fiducials.
  ```
  Suggestion: Add clear distribution terms covering the extension and bundled materials, or provide a verifiable existing grant.
- claude on re-check: **real: yes, blocking**: The repository tree has only CMakeLists.txt, README.md (95 bytes), CurveMaker/CurveMaker.py, icons and empty testing CMake files. A case-insensitive search for licen|copyright|MIT|BSD|Apache|GPL returned no matches. Top-level CMakeLists.txt (lines 1-21) and the header of CurveMaker.py (lines 1-22) give no license terms. The AGENTS.md admission policy treats missing distribution terms as blocking.
- gpt on re-check: **rating blocking**: The complete available tree has no license file, and a case-insensitive search of text files for license/licence, copyright, redistribution and permission found no matches. README.md:1-4 describes the project but supplies no terms: '3D Slicer scripted module to generage a curve from a list of fiducials.' CurveMaker/CMakeLists.txt:5-7 lists '${MODULE_NAME}.py' for packaging. Distribution permission is not established by the inspected repository; external permission or terms were not available for verification.
- gemini on re-check: **real: yes, blocking**: Checked the repository file tree (`list_files`), `README.md:1-4`, `CMakeLists.txt:1-21`, and `CurveMaker/CurveMaker.py:1-60` (plus a full-repo search for license/copyright terms). There is no LICENSE file and no licensing or redistribution terms anywhere in the repository. Under the rubric and AGENTS.md admission requirement 2 ("Missing terms or terms that explicitly prohibit that distribution block approval"), this is a blocking issue.

### D2. No license file or license terms in the repository
single; category license; raised by claude; outcome after cross-examination: **real, blocking (3 of 3)**
- **claude** (blocking, medium confidence, quote no quote) no file cited: The repository holds only CMakeLists, README, the module script and an icon. None of them state license terms. Without terms, users and the extension index have no explicit permission to redistribute the extension.
  Suggestion: Add a LICENSE file with an OSI-approved license (for example BSD, MIT or Apache-2.0), and state it in the README.
- claude on re-check: **real: yes, blocking**: The file listing and the license keyword search confirm there is no LICENSE file and no license terms in README.md, CMakeLists.txt or CurveMaker.py. Under the policy, missing distribution permission blocks approval. The finding cites no file, but the claim is accurate.
- gpt on re-check: **rating blocking**: The available file tree and text search show no licensing terms or license file. README.md:1-4 says '3D Slicer scripted module to generage a curve from a list of fiducials.' and provides no redistribution terms; the module identifies its contributors at CurveMaker/CurveMaker.py:16: '    parent.contributors = ["Junichi Tokuda (BWH), Laurent Chauvin (BWH)"]'. Explicit distribution permission is missing from the inspected repository; external terms were not verified.
- gemini on re-check: **real: yes, blocking**: Same underlying issue as D1: inspected all files in the repository (`README.md:1-4`, `CMakeLists.txt:1-21`, `CurveMaker/CurveMaker.py:1-60`, and CMake files) and confirmed there is no license file or licensing statement anywhere in the repository, which is blocking under admission requirement 2.


## Findings all reviewers agree on

### distanceToPoint returns a scalar, but callers unpack a tuple
minor; soundness; raised by claude, gemini, gpt
- **claude** (minor, high confidence, quote verified, other lines) [`CurveMaker/CurveMaker.py:952`](https://github.com/tokjun/CurveMaker/blob/32e2b08ae427074f0d4c98261d53857c9962382f/CurveMaker/CurveMaker.py#L952): If no curve has been generated yet (CurvePoly is None), the function returns a bare numpy.Inf. updateTargetFiducialsTable then unpacks `(err, evec)`, which raises a TypeError. `numpy.Inf` also no longer exists in numpy 2. This can happen when target fiducials are selected before any curve is generated.
  ```
  if self.CurvePoly == None:
        return numpy.Inf
  ```
  Suggestion: Return `(numpy.inf, numpy.zeros(3))` or skip the table update when there is no curve.
- **gemini** (minor, high confidence, quote verified) [`CurveMaker/CurveMaker.py:1032`](https://github.com/tokjun/CurveMaker/blob/32e2b08ae427074f0d4c98261d53857c9962382f/CurveMaker/CurveMaker.py#L1032): `distanceToPoint` normally returns a 2-tuple `(distance, minErrVec)`, and its caller at line 613 unpacks `(err, evec) = self.logic.distanceToPoint(pos, extrapolate)`. When `self.CurvePoly` is `None` (before a curve has been generated) or when the curve has fewer than 2 control points (leaving `self.CurvePoly` empty so `pts.GetId(0)` fails), selecting target fiducials raises `TypeError: cannot unpack non-iterable float object` or an index error.
  ```
      npoint = numpy.array(point)
  
      if self.CurvePoly == None:
        return numpy.Inf
  ```
  Suggestion: Return `(numpy.inf, numpy.array([0.0, 0.0, 0.0]))` when `self.CurvePoly is None` or has fewer than 2 points. Also replace deprecated `numpy.Inf` with `numpy.inf` for NumPy 2.0 compatibility.
- **gpt** (minor, high confidence, quote verified) [`CurveMaker/CurveMaker.py:1032`](https://github.com/tokjun/CurveMaker/blob/32e2b08ae427074f0d4c98261d53857c9962382f/CurveMaker/CurveMaker.py#L1032): The target table unpacks distanceToPoint into two values at line 613, but this branch returns only a scalar when no curve has been generated. Selecting a target containing fiducials before generating a curve therefore raises an exception instead of showing an unavailable measurement; NumPy 2 also removes the numpy.Inf alias.
  ```
      npoint = numpy.array(point)
  
      if self.CurvePoly == None:
        return numpy.Inf
  ```
  Suggestion: Return a consistent result or explicitly mark distances unavailable until a valid curve exists, and use numpy.inf.


## Findings from some reviewers

### CMake registers unittest in CurveMaker.py but no TestCase class exists
minor; packaging; raised by gemini
- **gemini** (minor, high confidence, quote verified) [`CurveMaker/CMakeLists.txt:21`](https://github.com/tokjun/CurveMaker/blob/32e2b08ae427074f0d4c98261d53857c9962382f/CurveMaker/CMakeLists.txt#L21): CurveMaker/CMakeLists.txt registers CurveMaker.py as a Python unittest via slicer_add_python_unittest, and requests WITH_GENERIC_TESTS in slicerMacroBuildScriptedModule, but CurveMaker.py does not inherit from ScriptedLoadableModule or define a CurveMakerTest(unittest.TestCase) subclass, causing CTest test runs to fail.
  ```
  if(BUILD_TESTING)
  
    # Register the unittest subclass in the main script as a ctest.
    # Note that the test will also be available at runtime.
    slicer_add_python_unittest(SCRIPT ${MODULE_NAME}.py)
  
  ```
  Suggestion: Either inherit from ScriptedLoadableModule / ScriptedLoadableModuleTest and implement CurveMakerTest, or remove slicer_add_python_unittest and WITH_GENERIC_TESTS.

### Curvature mode dereferences a possibly missing display node
minor; soundness; raised by claude
- **claude** (minor, medium confidence, quote verified) [`CurveMaker/CurveMaker.py:480`](https://github.com/tokjun/CurveMaker/blob/32e2b08ae427074f0d4c98261d53857c9962382f/CurveMaker/CurveMaker.py#L480): onCurvatureOff and onCurvatureOn call methods on the result of GetDisplayNode() without a None check. onCurvatureOff runs during setup, and a destination model without a display node would raise an exception. The code elsewhere does check for None.
  ```
  dispNode = self.logic.DestinationNode.GetDisplayNode()
          dispNode.ScalarVisibilityOff()
  ```
  Suggestion: Guard with `if dispNode:`.

### Curvature processing does not guard insufficient control points
minor; soundness; raised by gpt
- **gpt** (minor, high confidence, quote verified) [`CurveMaker/CurveMaker.py:980`](https://github.com/tokjun/CurveMaker/blob/32e2b08ae427074f0d4c98261d53857c9962382f/CurveMaker/CurveMaker.py#L980): The fewer-than-two-points branch at lines 944–948 leaves CurvePoly as None or initializes it empty, but curvature computation is still called and dereferences the polydata and its first two points. Enabling curvature on an empty source or deleting points during auto-update can therefore raise errors.
  ```
        if self.Curvature:
          ## If the curvature option is ON, calculate the curvature along the curve.
          (meanKappa, minKappa, maxKappa) = self.computeCurvatures(self.CurvePoly, curvatureValues)
          self.CurvePoly.GetPointData().AddArray(curvatureValues)
  ```
  Suggestion: Stop processing and clear the output and measurements when there are fewer than two usable points.

### Legacy import from __main__ and non-standard module structure
minor; soundness; raised by claude, gemini
- **claude** (minor, medium confidence, quote verified) [`CurveMaker/CurveMaker.py:3`](https://github.com/tokjun/CurveMaker/blob/32e2b08ae427074f0d4c98261d53857c9962382f/CurveMaker/CurveMaker.py#L3): Importing vtk, qt, ctk and slicer from `__main__` relies on a long-deprecated Slicer startup behaviour and may fail in current Slicer versions. The module and widget classes do not derive from ScriptedLoadableModule, ScriptedLoadableModuleWidget or ScriptedLoadableModuleLogic. They therefore miss the standard setup, reload and test hooks.
  ```
  from __main__ import vtk, qt, ctk, slicer
  ```
  Suggestion: Use `import vtk, qt, ctk, slicer` and `from slicer.ScriptedLoadableModule import *`, and subclass the standard base classes.
- **gemini** (info, high confidence, quote verified) [`CurveMaker/CurveMaker.py:11`](https://github.com/tokjun/CurveMaker/blob/32e2b08ae427074f0d4c98261d53857c9962382f/CurveMaker/CurveMaker.py#L11): CurveMaker was written for Slicer 4 using `vtkMRMLMarkupsFiducialNode` (which is legacy in Slicer 5) before Slicer introduced built-in `vtkMRMLMarkupsCurveNode` and `vtkMRMLMarkupsClosedCurveNode` in the core Markups module, which natively provide spline interpolation, tube display, curve length, and curvature measurement.
  ```
  class CurveMaker:
    def __init__(self, parent):
      parent.title = "Curve Maker"
      parent.categories = ["Informatics"]
      parent.dependencies = []
      parent.contributors = ["Junichi Tokuda (BWH), Laurent Chauvin (BWH)"]
  ```
  Suggestion: Document in the README and help text how this legacy module relates to Slicer's built-in Markups Curve nodes, or migrate to modern Slicer 5 Markups APIs.

### Missing check for fewer than 2 points before running curvature, tube filter, and distance calculations
minor; soundness; raised by gemini
- **gemini** (minor, high confidence, quote verified) [`CurveMaker/CurveMaker.py:610`](https://github.com/tokjun/CurveMaker/blob/32e2b08ae427074f0d4c98261d53857c9962382f/CurveMaker/CurveMaker.py#L610): When `self.SourceNode` has fewer than 2 control points, `updateCurve()` at lines 944-948 leaves `self.CurvePoly` uninitialized or empty (`self.CurvePoly.Initialize()`), and still runs `tubeFilter.SetInputData(self.CurvePoly)` and `computeCurvatures(self.CurvePoly, ...)` at lines 980-996. In `computeCurvatures` and `distanceToPoint`, `lines.GetCell(0, pts)` and `pts.GetId(0)` are called unconditionally without checking that the line cell has points, causing VTK errors or crashes on empty polydata.
  ```
          pos = [0.0, 0.0, 0.0]
  
          self.targetFiducialsNode.GetNthControlPointPosition(i,pos)
          (err, evec) = self.logic.distanceToPoint(pos, extrapolate)
  ```
  Suggestion: Guard `computeCurvatures`, `calculateLineLength`, `distanceToPoint`, and `tubeFilter` execution when `self.CurvePoly` is `None` or has fewer than 2 points.

### No implemented tests for curve and measurement behavior
minor; utility; raised by gpt
- **gpt** (minor, high confidence, quote verified) [`CurveMaker/Testing/Python/CMakeLists.txt:2`](https://github.com/tokjun/CurveMaker/blob/32e2b08ae427074f0d4c98261d53857c9962382f/CurveMaker/Testing/Python/CMakeLists.txt#L2): The additional test registration is commented out, and the inspected main module contains no test class. Endpoint, degenerate-point, and measurement errors therefore have no visible regression coverage.
  ```
  #slicer_add_python_unittest(SCRIPT ${MODULE_NAME}ModuleTest.py)
  ```
  Suggestion: Add automated tests for spline endpoints, distances, curvature, and empty or coincident points.

### Node observers survive widget cleanup
minor; soundness; raised by claude, gpt
- **claude** (info, medium confidence, quote verified) [`CurveMaker/CurveMaker.py:386`](https://github.com/tokjun/CurveMaker/blob/32e2b08ae427074f0d4c98261d53857c9962382f/CurveMaker/CurveMaker.py#L386): cleanup() does nothing, so observers on the source, destination and target nodes stay registered. The unit test hook is registered in CMake but the module defines no test class, and Testing/Python is empty.
  ```
    def cleanup(self):
      pass
  ```
- **gpt** (minor, high confidence, quote verified) [`CurveMaker/CurveMaker.py:386`](https://github.com/tokjun/CurveMaker/blob/32e2b08ae427074f0d4c98261d53857c9962382f/CurveMaker/CurveMaker.py#L386): Source, model, display, and target observers are registered elsewhere in the widget but are not removed on cleanup. Reloading the module can leave callbacks attached to scene nodes, producing duplicate updates or retaining obsolete widgets.
  ```
    def cleanup(self):
      pass
  ```
  Suggestion: Remove all registered observers and disable the scalar bar in cleanup.

### Open spline may omit the last control point
minor; soundness; raised by gpt
- **gpt** (minor, high confidence, quote verified, other lines) [`CurveMaker/CurveMaker.py:36`](https://github.com/tokjun/CurveMaker/blob/32e2b08ae427074f0d4c98261d53857c9962382f/CurveMaker/CurveMaker.py#L36): The loop stops before the upper parameter bound and does not explicitly add the final endpoint. Depending on floating-point stepping, the generated default spline and its length can end short of the last fiducial.
  ```
      else:
        while t < r[1]:
          points.InsertPoint(p, aSplineX.Evaluate(t), aSplineY.Evaluate(t), aSplineZ.Evaluate(t))
          t = t + tStep
          p = p + 1
        nOutputPoints = p
  ```
  Suggestion: Explicitly append the final control point and test that open curves reach both endpoints.

### Uninitialized observer tag attribute and missing observer cleanup
minor; soundness; raised by gemini
- **gemini** (minor, high confidence, quote verified) [`CurveMaker/CurveMaker.py:569`](https://github.com/tokjun/CurveMaker/blob/32e2b08ae427074f0d4c98261d53857c9962382f/CurveMaker/CurveMaker.py#L569): In setup() and __init__(), self.tag is commented out (`#self.tag = 0` at line 43) and never initialized. However, during setup(), `self.targetFiducialsSelector.setMRMLScene(slicer.mrmlScene)` triggers `currentNodeChanged` if a fiducial node is already in the scene, or when a user selects one later, if `self.targetFiducialsNode` were ever set before `self.tag` is defined, accessing `self.tag` raises AttributeError. Even in normal flow, `cleanup()` at line 386 is a no-op (`pass`) and never removes `self.tag`, `self.tagSourceNode`, `self.tagDestinationNode`, or `self.tagDestinationDispNode`.
  ```
    def onTargetFiducialsSelected(self):
  
      # Remove observer if previous node exists
      if self.targetFiducialsNode and self.tag:
        self.targetFiducialsNode.RemoveObserver(self.tag)
  ```
  Suggestion: Initialize `self.tag = None` in `setup()` and remove all VTK observers (`tagSourceNode`, `tagDestinationNode`, `tagDestinationDispNode`, `tag`) in `cleanup()`.

### Zero-length curve segments break or distort distance measurements
minor; soundness; raised by gpt
- **gpt** (minor, high confidence, quote verified) [`CurveMaker/CurveMaker.py:1057`](https://github.com/tokjun/CurveMaker/blob/32e2b08ae427074f0d4c98261d53857c9962382f/CurveMaker/CurveMaker.py#L1057): Coincident adjacent points produce a zero-length segment. If it is first, nnvec is uninitialized and calculation fails; if it occurs later, the previous segment's direction is reused and the distance may be incorrect.
  ```
        # Normal vector along the segment
        nvec = p2-p1
        norm = numpy.linalg.norm(nvec)
        if norm != 0:
          nnvec = nvec / norm
  
  ```
  Suggestion: Handle zero-length segments explicitly and test repeated points.


## Reviewer summaries

### Claude Sonnet 5.5 (`anthropic/claude-sonnet-5.5`): needs fixes
I read the whole extension: one Python module and its CMake files. I found no network access, downloads, pip installs, subprocesses, eval or exec, or file writes, so safety and environment look clean. The main problem is that the repository has no license file and no license text anywhere. That means distribution permission is unclear, which the admission policy treats as blocking. The module also uses legacy conventions: `from __main__ import ...`, no ScriptedLoadableModule base classes, and `numpy.Inf`. It has some robustness bugs and no real tests. The catalog entry uses `scm_revision` "master", a branch. That is allowed, but the reviewed commit is not pinned. 🔴 Do not merge yet: the license is missing.
Not checked: The content of CurveMaker/Resources/Icons and CurveMaker.png (binary files).; Whether the module runs in current Slicer, since I could not run anything.; Whether the 'master' branch head equals the stated commit 32e2b08 at review time.; External wiki URLs for the icon and screenshots.

### Gemini 4 Argon (`google/gemini-4-argon`): needs fixes
CurveMaker is a simple, self-contained scripted module that builds a 3D tube curve from markups fiducials and computes length, curvature, and point-to-curve distances. It is safe and makes no changes to Slicer's environment. However, the repository does not contain a LICENSE file or any licensing statement permitting distribution, which blocks admission under the Extensions Index review policy. There are also minor soundness issues (missing observer cleanup, unhandled empty-curve edge cases in `distanceToPoint` and `updateCurve`, and an unimplemented unittest registered in CMake).

🔴 Do not merge yet: Missing license file/terms in the repository permitting distribution.
Not checked: External wiki documentation and icon/screenshot URLs on slicer.org (no network access in review environment)
Questions for the author: Could you add a LICENSE file to the repository specifying the open-source license terms under which CurveMaker may be distributed?

### GPT-6.1 Terra (`openai/gpt-6.1-terra`): needs fixes
The available source contains no distribution license, so permission to distribute it must be supplied. Several non-blocking correctness issues affect curve endpoints, distance measurements, and empty inputs. The catalog’s branch and the provided commit could not be independently resolved. 🔴 Do not merge yet: add distribution terms and verify the catalog source and revision.
Not checked: Could not access the remote repository or independently verify that master resolves to the supplied commit 32e2b08ae427074f0d4c98261d53857c9962382f.; Could not run Slicer, configure or build the extension, validate the catalog entry, or inspect CI results.; Could not check external wiki documentation or any distribution permission that might exist outside the available repository.; Binary icon contents and provenance were not independently verified.
Questions for the author: Can you provide distribution terms covering the extension source and bundled icon?

