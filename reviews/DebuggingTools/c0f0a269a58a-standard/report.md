# AI review: DebuggingTools

> **AI-generated review, not yet checked by a maintainer.** Several AI models (listed below) read this extension's source as text; nothing was run. Findings can be wrong. Quotes were checked automatically against the source; anything marked *unverified* may be invented. A Slicer maintainer's verdict, when there is one, is shown on the dashboard.

- Source: https://github.com/SlicerRt/SlicerDebuggingTools.git at commit `c0f0a269a58a006a46a62a827caa3789a301921f`
- Context: Extensions Index catalog entry
- Panel: standard (Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`), Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`), DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`), Claude Haiku 5.5, code only (`anthropic/claude-haiku-5.5`))
- Reviewed 2027-01-01T12:04:14Z; cost $0.09

## Overall

| Criterion | deepseek | flash-lite | haiku |
|---|---|---|---|
| safety | minor | ok | concern |
| environment | concern | ok | concern |
| packaging | ok | ok | minor |
| license | ok | ok | ok |
| soundness | minor | ok | concern |
| utility | ok | ok | minor |
| **overall** | minor issues | no concerns | needs fixes |

## What each reviewer says the extension does

- **deepseek**: DebuggingTools is a developer-oriented Slicer extension bundling three modules: a Python remote-debugger connector (PyCharm/Eclipse pydevd, Visual Studio/VS Code debugpy), a node Modified-event timing statistics module, and a node inspector that can create Python console variables.
- **flash-lite**: DebuggingTools is a 3D Slicer extension providing developer tools including Python remote debugging (PyDev/debugpy), node modified statistics, and node information viewers.
- **haiku**: DebuggingTools is a Slicer extension of developer utilities: a remote Python debugger front-end (PyCharm, VS Code/debugpy, Visual Studio, Eclipse/PyDev), a MRML node-info browser, and a node Modified-event timing tool. It is intended for Slicer module developers and debugging users.

## Disagreements (start here)

### D1. Node name interpolated into Python source executed in the Slicer console
partial; category safety; raised by deepseek, haiku; outcome after cross-examination: **real, major (3 of 3)**
- **deepseek** (minor, high confidence, quote verified) [`NodeInfo/NodeInfo.py:248`](https://github.com/SlicerRt/SlicerDebuggingTools/blob/c0f0a269a58a006a46a62a827caa3789a301921f/NodeInfo/NodeInfo.py#L248): `onCreateVariableClicked` builds source text from the current node's name and ID and passes it to `pythonManager().executeString`. A node name containing a quote or newline (e.g. from a scene file received from a colleague) breaks the statement or injects arbitrary Python that runs in the user's Slicer session when the button is clicked. Impact is limited because the user must click the button in a developer tool, but it is an avoidable code-injection path.
  ```
      pm.executeString(self.getNodeVariableName()+"=slicer.mrmlScene.GetNodeByID('"+currentNode.GetID()+"')")
      pm.executeString("print('Created variable: " + currentNode.GetName() + " (" + currentNode.GetID()
  ```
  Suggestion: Use `repr()`/`json.dumps` for the ID and name, or set the variable via `pythonManager().addObjectToPythonMain` / `slicer.util.getNode` instead of building source strings.
- **haiku** (major, high confidence, quote verified) [`NodeInfo/NodeInfo.py:249`](https://github.com/SlicerRt/SlicerDebuggingTools/blob/c0f0a269a58a006a46a62a827caa3789a301921f/NodeInfo/NodeInfo.py#L249): onCreateVariableClicked passes the raw node name into pythonManager().executeString as source code inside a single-quoted string literal. A node name containing a quote and Python syntax (for example a name derived from a crafted DICOM series description or file name) breaks out of the literal and runs arbitrary code when the user clicks 'Create variable in Python console'. The same concern applies to the variable name path at line 248 to a lesser degree, since getNodeVariableName strips non-word characters. Fix by printing via a repr()-escaped value or by calling Python functions directly rather than building source strings.
  ```
  pm.executeString("print('Created variable: " + currentNode.GetName() + " (" + currentNode.GetID()
  ```
  Suggestion: Avoid executeString with interpolated data. Set the variable through a direct Python call (e.g., set a namespace entry with the node object) or pass the name through repr().
- haiku on re-check: **rating concern**: NodeInfo/NodeInfo.py:249-250 builds Python source by concatenating the raw node name and ID into a single-quoted literal: `pm.executeString("print('Created variable: " + currentNode.GetName() + " (" + currentNode.GetID() + ") -> " + self.getNodeVariableName() + "')")`. A name containing `'` breaks the literal, and a crafted name such as `x');<code>;print('` runs arbitrary code in the user's Slicer session. The variable name itself (line 242, `re.sub(r'\W+', '', ...)`) is sanitized, so the risk is in the print line, and line 248 also puts the raw node ID into a quoted literal. The trigger needs a node with a hostile name or ID, such as one loaded from a shared scene, plus a user click on a developer-tool button, so I rate it major, not blocking. Apostrophe-containing names also make the print statement raise SyntaxError, which is a functional bug in its own right.
- flash-lite on re-check: **rating minor**: NodeInfo/NodeInfo.py:249-250 interpolates currentNode.GetName() directly into pythonManager().executeString string literal. A node name containing quotes and code can execute arbitrary Python in the user session.
- deepseek on re-check: **real: yes, major**: NodeInfo/NodeInfo.py:245-250 builds Python source by string concatenation and passes it to pythonManager().executeString: `pm.executeString("print('Created variable: " + currentNode.GetName() + " (" + currentNode.GetID()` ... `+ ") -> " + self.getNodeVariableName() + "')")`. The node name is not escaped, so a name containing `'` (e.g. from a scene file received from a colleague, or a DICOM series description) breaks out of the string literal and runs arbitrary Python in the user's session when 'Create variable in Python console' is clicked. The variable-name path (line 248) is safer because getNodeVariableName() strips non-word characters (lines 237-243), but the ID path is also unescaped. Real injection, but it needs an explicit click in a developer tool whose user already has a Python console, so I rate it major rather than blocking; fix by using repr()/json escaping or by calling Python APIs directly instead of building source text.

### D2. debugpy installed into Slicer's Python without user confirmation, including from a status check
partial; category environment; raised by deepseek, haiku; outcome after cross-examination: **real, major (3 of 3)**
- **deepseek** (major, high confidence, quote verified, other lines) [`PyDevRemoteDebug/PyDevRemoteDebug.py:246`](https://github.com/SlicerRt/SlicerDebuggingTools/blob/c0f0a269a58a006a46a62a827caa3789a301921f/PyDevRemoteDebug/PyDevRemoteDebug.py#L246): `isConnected()` calls `slicer.util.pip_install('debugpy')` when the import fails. `isConnected()` is invoked from `updateGUIFromLogic()` (line 156), which runs during module widget setup, and from `onDebuggerAutoConnect()` (line 277) at startup when auto-connect was previously enabled. So merely opening the module (or starting Slicer with auto-connect on) installs a package into Slicer's shared Python environment without asking the user, contrary to the policy that package installation requires user confirmation.
  ```
        try:
          import debugpy
        except ImportError:
          slicer.util.pip_install('debugpy')
  ```
  Suggestion: Move the install into the explicit `connect()` action, show a confirmation dialog (or use `slicer.util.pip_install` only after a user click), and make `isConnected()` a pure check that returns False when debugpy is absent.
- **haiku** (major, high confidence, quote verified) [`PyDevRemoteDebug/PyDevRemoteDebug.py:498`](https://github.com/SlicerRt/SlicerDebuggingTools/blob/c0f0a269a58a006a46a62a827caa3789a301921f/PyDevRemoteDebug/PyDevRemoteDebug.py#L498): isConnected() is called from updateGUIFromLogic() during widget setup, so merely opening the Python debugger module with VisualStudio Code selected triggers a pip install into Slicer's shared environment. This happens at every startup path that calls isConnected too. The install is not confirmed and not pinned, and it changes the shared environment for users who never connect a debugger.
  ```
  slicer.util.pip_install('debugpy')
  ```
  Suggestion: Only install after the user clicks Connect and confirms, and avoid calling isConnected() (which installs) from the GUI refresh path.
- haiku on re-check: **rating concern**: PyDevRemoteDebug/PyDevRemoteDebug.py:493-498: `def isConnected(self): if self.isDebuggerDebugpy(): try: import debugpy except ImportError: slicer.util.pip_install('debugpy')`. It is called from updateGUIFromLogic at line 156 (widget refresh) and from onDebuggerAutoConnect at line 277. The install is gated on the debugpy-based debugger (VisualStudio or VisualStudio Code) being selected, which I did not verify as the default. Once that debugger is selected, opening the module or starting with auto-connect changes Slicer's shared Python environment with no confirmation and no version pin. That is a real environment problem under the rubric and the AGENTS.md policy on package installation without user confirmation. I rate environment concern.
- flash-lite on re-check: **real: yes, major**: PyDevRemoteDebug/PyDevRemoteDebug.py:498 calls slicer.util.pip_install('debugpy') inside isConnected() without user confirmation when debugpy is missing.
- deepseek on re-check: **real: yes, major**: PyDevRemoteDebug/PyDevRemoteDebug.py:493-503: `def isConnected(self): if self.isDebuggerDebugpy(): try: import debugpy except ImportError: slicer.util.pip_install('debugpy')`. isConnected() is called from updateGUIFromLogic() (line 156), which is called unconditionally from setup() at line 124, so merely opening the Python debugger module while the saved debugger setting is VisualStudio/VisualStudio Code installs debugpy into Slicer's shared Python without any confirmation. It is also reached at startup via slicer.app.connect("startupCompleted()", self.onDebuggerAutoConnect) (line 31) -> logic.onDebuggerAutoConnect() -> isConnected() (line 277) when auto-connect was previously enabled. debugpy is not a Slicer-bundled package and does not pull Qt/VTK, but the policy requires user confirmation for package installation, and a query function should not install anything. Additional inconsistency: isConnected() installs unpinned 'debugpy' while connect() installs 'debugpy!=1.8.16' (line 589), so the known-bad version can be installed first and the pin never applied.

### D3. Rating of safety
rating dispute; category safety; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled: concern (concern, minor, concern)**
Ratings: deepseek minor, flash-lite ok, haiku concern
- haiku on re-check: **rating concern**: The code-injection path in NodeInfo/NodeInfo.py:249-250 is real (see D1). Its trigger needs a crafted node name or ID and a deliberate click on a developer-only button, so it is not an ordinary-use blocking harm. The rubric's 'executing data from files users share' language is close, though, so I would not go below concern. Deepseek's minor is too low, and haiku's concern is the better fit. Flash-lite's ok ignores the real path. Separately, the pip_install in isConnected (D2) is an environment issue, not a safety one. I rate safety concern.
- flash-lite on re-check: **rating minor**: NodeInfo code injection path is present in a developer utility module, warranting a minor safety concern.
- deepseek on re-check: **rating concern**: Safety rests on the verified unescaped node-name interpolation into executeString at NodeInfo/NodeInfo.py:248-250 (major). I found no data exfiltration, no telemetry, no download-and-execute of unverified binaries, and no concealed behavior in the files I read (NodeInfo/NodeInfo.py, PyDevRemoteDebug/PyDevRemoteDebug.py, root CMakeLists.txt). The debugger's listening port (debugpy.listen, line 596) is the module's advertised function and is user-initiated. A major finding supports 'concern'.

### D4. Rating of environment
rating dispute; category environment; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled: concern (concern, concern, concern)**
Ratings: deepseek concern, flash-lite ok, haiku concern
- haiku on re-check: **rating concern**: Same evidence as D2: PyDevRemoteDebug/PyDevRemoteDebug.py:494-498 runs slicer.util.pip_install('debugpy') with no user confirmation and no pin, reachable from widget setup (line 156) and auto-connect (line 277). This changes Slicer's shared environment for users who never connect a debugger, which is a concern. Flash-lite's ok does not account for this. The rating stays concern, not blocking, because the install is limited to debugpy and only occurs when a debugpy-based debugger is selected.
- flash-lite on re-check: **rating concern**: Automatic pip install of debugpy without user confirmation modifies Slicer's shared environment upon opening/using the module, warranting a concern for environment.
- deepseek on re-check: **rating concern**: Environment rests on the verified unconfirmed pip_install('debugpy') inside isConnected() (PyDevRemoteDebug/PyDevRemoteDebug.py:493-503), reachable from widget setup (line 124 -> 156) and from startup auto-connect (line 31 -> 277). Also noted: sys.path.insert(0, pydevdPath) with a user-selected path (lines 489-490) and NodeInfo's startup hook that sets slicer.nodes and injects `from slicer import nodes as n` into the console namespace for every user (NodeInfo/NodeInfo.py:24, 32-35). No downgrade/pin of Slicer-bundled packages and no PyTorch involvement. A major finding supports 'concern'.

### D5. Rating of soundness
rating dispute; category soundness; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled: minor (minor, concern, minor)**
Ratings: deepseek minor, flash-lite ok, haiku concern
- haiku on re-check: **rating minor**: NodeInfo/NodeInfo.py:249-250 has a real robustness bug: a node name with an apostrophe produces a SyntaxError in the print statement. The variable assignment on line 248 uses only the sanitized name and the ID, so it still succeeds, and the impact is a failed console message, not data loss or harm. That makes it minor. Haiku's concern overstates it, and flash-lite's ok misses a real defect. The pip_install at PyDevRemoteDebug.py:498 is an environment issue, not a soundness defect in the error handling. Rating: minor.
- flash-lite on re-check: **rating concern**: Soundness is affected by implicit package installation and minor code injection / robust error handling issues in developer tools, rating concern.
- deepseek on re-check: **rating minor**: Real but small defects: (a) isConnected() has an install side effect and installs unpinned 'debugpy' (PyDevRemoteDebug/PyDevRemoteDebug.py:498) while connect() pins 'debugpy!=1.8.16' (line 589), so the author's version workaround can be bypassed; (b) NodeInfo/NodeInfo.py:223 and 231 set `self.showHiddenNodesCheckBox.checked = True` programmatically, which does not emit toggled, so onShowHiddenNodesChecked (line 234) is not called and the hidden node may not actually be shown; (c) getNodeVariableName() (lines 237-243) can return an empty string for a name made only of special characters, producing a syntax error in the console. Otherwise the ScriptedLoadableModule structure is conventional, heavy imports are inside functions, errors are surfaced via tryWithErrorDisplay/RuntimeError, and there are no observers left dangling (cleanup is a no-op). I rate soundness minor.


## Findings from some reviewers

### Debugger listens on a TCP port; README advises opening it in the firewall
minor; safety; raised by haiku
- **haiku** (minor, medium confidence, quote verified) [`PyDevRemoteDebug/PyDevRemoteDebug.py:596`](https://github.com/SlicerRt/SlicerDebuggingTools/blob/c0f0a269a58a006a46a62a827caa3789a301921f/PyDevRemoteDebug/PyDevRemoteDebug.py#L596): When the user clicks Connect with VS Code or VisualStudio selected, Slicer starts a debugpy server with no authentication. Any client that can reach the port can run code inside Slicer. README.md line 58 tells Linux users to open port 5678 in the firewall, which widens exposure beyond localhost. I did not verify the default bind address of debugpy.listen for an integer port, so the exposure level is unverified.
  ```
  debugpy.listen(self.getPortNumber())
  ```
  Suggestion: Bind explicitly to 127.0.0.1 and document that the port must not be exposed to other hosts. Remove the firewall instruction or restrict it to the SSH tunnel case.

### Division by zero possible when computing updates-per-second
minor; soundness; raised by deepseek
- **deepseek** (minor, low confidence, quote verified) [`NodeModifiedStatistics/NodeModifiedStatistics.py:259`](https://github.com/SlicerRt/SlicerDebuggingTools/blob/c0f0a269a58a006a46a62a827caa3789a301921f/NodeModifiedStatistics/NodeModifiedStatistics.py#L259): `setOutputLineEdits` computes `1/movingAverageSec`; if all sampled intervals are zero (very fast Modified events on a coarse clock) this raises ZeroDivisionError inside the ModifiedEvent callback, which propagates into the observed node's Modified() call.
  ```
        self.ouputLineEdits[1].setText('%.1f' % (1/movingAverageSec))
  ```
  Suggestion: Guard against a zero average before dividing.

### Empty cleanup() leaves observers and dock widgets behind
minor; soundness; raised by deepseek, haiku
- **deepseek** (minor, medium confidence, quote verified) [`NodeModifiedStatistics/NodeModifiedStatistics.py:131`](https://github.com/SlicerRt/SlicerDebuggingTools/blob/c0f0a269a58a006a46a62a827caa3789a301921f/NodeModifiedStatistics/NodeModifiedStatistics.py#L131): All three widgets define `cleanup()` as `pass`, so the ModifiedEvent observer added in `addModifiedObserver` and the NodeInfo dock widgets are not removed when the module widget is torn down or the module is reloaded, which can leave stale callbacks touching deleted Qt widgets.
  ```
    def cleanup(self):
      pass
  ```
  Suggestion: Call `self.logic.removeModifiedObserver()` in cleanup, and remove created dock widgets in NodeInfo's cleanup.
- **haiku** (minor, medium confidence, quote verified) [`NodeModifiedStatistics/NodeModifiedStatistics.py:131`](https://github.com/SlicerRt/SlicerDebuggingTools/blob/c0f0a269a58a006a46a62a827caa3789a301921f/NodeModifiedStatistics/NodeModifiedStatistics.py#L131): The logic adds a ModifiedEvent observer on the user's node (line 225), but the widget's cleanup() is empty. The observer persists after the module is torn down until removeModifiedObserver is triggered. Fixing this is a minor robustness item.
  ```
  def cleanup(self):
        pass
  ```
  Suggestion: Call self.logic.removeModifiedObserver() in cleanup().

### No active tests and no sample data
minor; utility; raised by haiku
- **haiku** (minor, high confidence, quote verified) [`PyDevRemoteDebug/Testing/Python/CMakeLists.txt:2`](https://github.com/SlicerRt/SlicerDebuggingTools/blob/c0f0a269a58a006a46a62a827caa3789a301921f/PyDevRemoteDebug/Testing/Python/CMakeLists.txt#L2): The test registration is commented out in all three modules, and the unittest classes are only template stubs that call getters. Regressions in the debugger connection logic will not be caught.
  ```
  #slicer_add_python_unittest(SCRIPT ${MODULE_NAME}ModuleTest.py)
  ```
  Suggestion: Enable the tests or add checks for the settings and path-detection logic.

### Output table columns of a user-selected table are removed
minor; soundness; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`NodeModifiedStatistics/NodeModifiedStatistics.py:163`](https://github.com/SlicerRt/SlicerDebuggingTools/blob/c0f0a269a58a006a46a62a827caa3789a301921f/NodeModifiedStatistics/NodeModifiedStatistics.py#L163): `resetStatsDisplay()` calls `RemoveAllColumns()` on whatever table node is currently selected in the output selector, which may be a table the user created for other purposes; its data is destroyed without confirmation.
  ```
      if self.sampleList.mrmlTableNode():
        self.sampleList.mrmlTableNode().RemoveAllColumns()
  ```
  Suggestion: Only clear a table the module itself created, or ask before clearing a table that already has columns.

### PyCharm path assignment overwritten on the next line
minor; soundness; raised by haiku
- **haiku** (minor, high confidence, quote verified) [`PyDevRemoteDebug/PyDevRemoteDebug.py:459`](https://github.com/SlicerRt/SlicerDebuggingTools/blob/c0f0a269a58a006a46a62a827caa3789a301921f/PyDevRemoteDebug/PyDevRemoteDebug.py#L459): Line 458 assigns pyCharmPath using pycharm.exe, and line 459 overwrites it using pycharm64.exe. For the pycharm.exe registry entry the result is wrong (find returns -1 and the slice is garbage), so auto-detection fails on some installs. This is an ordinary bug, not a safety issue.
  ```
  pyCharmPath = value[:value.find(r"\bin\pycharm64.exe")]
  ```
  Suggestion: Use an if/else or try each executable name and keep the first match.

### Startup hook injects a global 'n' into the Python console for all users
minor; environment; raised by haiku
- **haiku** (minor, medium confidence, quote verified, other lines) [`NodeInfo/NodeInfo.py:35`](https://github.com/SlicerRt/SlicerDebuggingTools/blob/c0f0a269a58a006a46a62a827caa3789a301921f/NodeInfo/NodeInfo.py#L35): NodeInfo connects to startupCompleted in every Slicer session and adds slicer.nodes plus a console import of 'n', even for users who never open the module. This is a global side effect at startup, though a benign one.
  ```
  pm.executeString("from slicer import nodes as n")
  ```
  Suggestion: Make the console helper opt-in, for example behind a setting, or document the global effect.

### User-chosen directory prepended to sys.path of the whole Slicer process
minor; environment; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`PyDevRemoteDebug/PyDevRemoteDebug.py:489`](https://github.com/SlicerRt/SlicerDebuggingTools/blob/c0f0a269a58a006a46a62a827caa3789a301921f/PyDevRemoteDebug/PyDevRemoteDebug.py#L489): `updatePydevdPath()` inserts the pydevd directory (or PyCharm debug egg path) at `sys.path[0]`, changing module resolution for every subsequent import in the Slicer process, including other extensions. This is inherent to pydevd usage but is a global side effect performed silently on connect/status checks.
  ```
        if sys.path[0]!=pydevdPath:
          sys.path.insert(0,pydevdPath)
  ```
  Suggestion: Document the sys.path change in the module help, and only apply it inside the explicit connect action rather than in `isConnected()`.

### Tests are template stubs; no real coverage of the debugger connection logic
info; utility; raised by deepseek
- **deepseek** (info, high confidence, quote verified) [`PyDevRemoteDebug/PyDevRemoteDebug.py:676`](https://github.com/SlicerRt/SlicerDebuggingTools/blob/c0f0a269a58a006a46a62a827caa3789a301921f/PyDevRemoteDebug/PyDevRemoteDebug.py#L676): The module tests only call getters (PyDevRemoteDebug.py:676-685) and the NodeInfo test depends on a 'Selection' node existing; the Testing/Python CMakeLists files are entirely commented out, so no additional tests are registered.
  ```
        # Just call a few basic methods that don't change any settings
  ```
  Suggestion: Add a test that exercises the settings round-trip and path validation logic without a live debugger.


## Reviewer summaries

### DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`): minor issues
Reviewed the three module scripts, CMake files, LICENSE and README at the catalog revision. No concealed behavior, no telemetry, no data exfiltration, no bundled binaries beyond icons/screenshots. Main issues are environment-related: `slicer.util.pip_install('debugpy')` is called from `isConnected()` (which runs on module widget setup and on startup auto-connect) without asking the user, and `sys.path.insert(0, pydevdDir)` mutates the shared interpreter. NodeInfo builds Python code by string concatenation from node names/IDs and executes it via `pythonManager().executeString`, which can break or inject code from a crafted scene. BSD-3-Clause license is present and permits distribution. Recommend merge with non-blocking fixes.
Not checked: Could not verify the catalog revision c0f0a269a58a006a46a62a827caa3789a301921f against the upstream repository (no network access); the catalog entry pins `scm_revision: master`, so the reviewed files are those provided in this review context.; Did not inspect binary files (DebuggingTools.png, DebuggingTools.xcf, Docs/*.png, module icons) beyond their presence and size.; Did not run the extension or its tests; no Slicer installation available.; Did not verify behavior of third-party debugpy/pydevd packages that the module imports at runtime.

### Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`): no concerns
DebuggingTools is a well-structured developer extension for 3D Slicer that facilitates Python debugging across multiple IDEs (PyCharm, VS Code, Eclipse, Visual Studio), node modification performance monitoring, and MRML node inspection. The code follows Slicer conventions, uses proper CMake installation macros, and includes clear documentation and tests. No blocking or major issues were identified.
Not checked: Full execution in 3D Slicer environment

### Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`): needs fixes
The code is small, readable, and has no network transmission, obfuscation, or downloaded payloads. Main concerns: (1) NodeInfo builds Python source from node names and runs it via pythonManager().executeString, so a crafted node name can inject code when the user clicks a button; (2) the debugger-connect path silently pip-installs debugpy when the module is opened, and listens on a TCP port that the README tells users to open in the firewall. Packaging is straightforward and the BSD-style LICENSE is present. Tests are essentially absent. Overall: needs fixes, none blocking on my reading.
Not checked: Did not resolve the scm_revision 'master' to commit c0f0a269a58a006a46a62a827caa3789a301921f; I only read the files as provided.; Did not verify debugpy.listen default bind address, PyDev/pydevd behavior, or PyCharm pydevd_pycharm APIs against upstream docs.; Binary assets (icons, screenshots, .xcf) were not inspected beyond their listed sizes.; Did not run the extension or the CMake build; no Slicer installation was available.; Did not check Slicer-version compatibility of the findChildren widget names or the slicer.qMRMLNodeComboBox API.
Questions for the author: Should the node-name console injection in NodeInfo be fixed before release, or is the author aware of the quote-breaking case?; Is the debugpy listener intended to be reachable from other hosts? If not, can the bind address be pinned to localhost?; Can debugpy installation be moved behind the Connect button with user confirmation?

