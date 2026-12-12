# AI review: MouseMaster

> **AI-generated review, not yet checked by a maintainer.** Several AI models (listed below) read this extension's source as text; nothing was run. Findings can be wrong. Quotes were checked automatically against the source; anything marked *unverified* may be invented. A Slicer maintainer's verdict, when there is one, is shown on the dashboard.

- Source: https://github.com/benzwick/SlicerMouseMaster.git at commit `9bebc08d1339f1bfeb90b7168c203a8d8f408e19`
- Context: Extensions Index catalog entry
- Panel: triage (Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`), Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`), DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`))
- Reviewed 2026-12-08T21:02:54Z; cost $0.06

## Overall

| Criterion | deepseek | flash-lite | haiku |
|---|---|---|---|
| safety | concern | ok | concern |
| environment | minor | ok | ok |
| packaging | blocking | ok | blocking |
| license | ok | ok | ok |
| soundness | concern | ok | concern |
| utility | minor | ok | minor |
| **overall** | needs fixes | no concerns | needs fixes |

## What each reviewer says the extension does

- **deepseek**: MouseMaster is a Slicer module that remaps extra mouse buttons (back/forward/thumb/extra) to Slicer actions using per-module presets, with a button-detection wizard and JSON preset import/export. It targets Slicer users with multi-button mice who want faster navigation and editing workflows.
- **flash-lite**: MouseMaster is a 3D Slicer extension that provides advanced mouse button remapping, workflow presets, and context-sensitive bindings for multi-button mice, along with interactive button detection and profile management.
- **haiku**: MouseMaster is a 3D Slicer scripted extension that remaps extra mouse buttons to Slicer actions, with JSON presets, mouse profiles, and an interactive button-detection wizard. It is aimed at Slicer users with multi-button mice who want per-module button bindings.

## Disagreements (start here)

### D1. Built-in presets live outside the module directory and are not installed
single; category packaging; raised by deepseek; outcome after cross-examination: **not re-checked**
- **deepseek** (blocking, high confidence, quote verified) [`MouseMaster/MouseMaster.py:176`](https://github.com/benzwick/SlicerMouseMaster/blob/9bebc08d1339f1bfeb90b7168c203a8d8f408e19/MouseMaster/MouseMaster.py#L176): presets/builtin/*.json is at the repository root, one level above the MouseMaster/ module directory, and the module CMakeLists (MouseMaster/CMakeLists.txt:5-11) installs nothing from it. In an installed extension __file__ is <Slicer>/lib/Slicer-X.Y/qt-scripted-modules/MouseMaster.py, whose parent.parent has no presets/ subdirectory, so PresetManager loads zero presets: the preset selector stays empty, _checkCanApply never enables the button, and the same broken path is used by the startup auto-enable code (MouseMaster.py:94-96). Move the presets into the module (e.g. MouseMaster/Resources/Presets) and install them as Python resources, and resolve the path relative to __file__ only.
  ```
          module_dir = Path(__file__).parent
          project_dir = module_dir.parent
          self._presetManager = PresetManager(
              builtin_dir=project_dir / "presets" / "builtin",
  ```
  Suggestion: Ship presets inside MouseMaster/Resources and list them in MODULE_PYTHON_RESOURCES so the runtime path resolves in both source and installed layouts.

### D2. MouseMasterLib Python package is imported but never installed by CMake
partial; category packaging; raised by deepseek, haiku; outcome after cross-examination: **not re-checked**
- **deepseek** (blocking, high confidence, quote verified) [`MouseMaster/CMakeLists.txt:5`](https://github.com/benzwick/SlicerMouseMaster/blob/9bebc08d1339f1bfeb90b7168c203a8d8f408e19/MouseMaster/CMakeLists.txt#L5): slicerMacroBuildScriptedModule installs only the files listed in MODULE_PYTHON_SCRIPTS/MODULE_PYTHON_RESOURCES (here MouseMaster.py plus the icon). MouseMaster.py:14-18 does `from MouseMasterLib import MouseMasterEventHandler, PresetManager` and imports action_registry/button_detector/mouse_profile/preset_manager, and MouseMasterLib/__init__.py re-imports all of them. In an extension installed from the catalog, none of those files exist in the module directory, so the module raises ImportError at load time and the extension is completely non-functional for every user.
  ```
  set(MODULE_PYTHON_SCRIPTS
    ${MODULE_NAME}.py
    )
  ```
  Suggestion: Add the library and data to the module CMake, e.g. set MODULE_PYTHON_SCRIPTS to include MouseMasterLib/*.py and add Resources/MouseDefinitions/*.json to MODULE_PYTHON_RESOURCES (or use a slicerMacroAddPythonPackage-style install), and verify a clean build/install tree contains them.
- **haiku** (blocking, medium confidence, quote verified) [`MouseMaster/CMakeLists.txt:5`](https://github.com/benzwick/SlicerMouseMaster/blob/9bebc08d1339f1bfeb90b7168c203a8d8f408e19/MouseMaster/CMakeLists.txt#L5): MouseMaster.py imports MouseMasterLib at module top level. MouseMaster/CMakeLists.txt passes only MouseMaster.py and the icon to slicerMacroBuildScriptedModule, so the MouseMasterLib package, Resources/MouseDefinitions, and root presets/builtin are never installed. A user installing the built extension would likely get an ImportError when the module loads, so the extension would not work.
  ```
  set(MODULE_PYTHON_SCRIPTS
    ${MODULE_NAME}.py
    )
  
  set(MODULE_PYTHON_RESOURCES
    Resources/Icons/${MODULE_NAME}.png
  ```
  Suggestion: Add every MouseMasterLib/*.py to MODULE_PYTHON_SCRIPTS (or install the package directory explicitly), and install MouseDefinitions and the built-in presets, then verify the built extension loads in Slicer.

### D3. Imported preset id is used unsanitized as a filename, allowing writes outside the preset directory
partial; category safety; raised by deepseek, haiku; outcome after cross-examination: **not re-checked**
- **deepseek** (minor, medium confidence, quote verified) [`MouseMaster/MouseMasterLib/preset_manager.py:367`](https://github.com/benzwick/SlicerMouseMaster/blob/9bebc08d1339f1bfeb90b7168c203a8d8f408e19/MouseMaster/MouseMasterLib/preset_manager.py#L367): preset.id is red entirely from the imported JSON (Preset.from_dict) and is concatenated into a path without sanitisation, so a shared preset with `"id": "../../../../.config/someapp/config"` makes import_preset -> save_preset overwrite that file (content is JSON, name must end in .json); delete_preset (line 385-387) unlinks a path built the same way. The same pattern is used for detected mouse profiles built from a free-text field (MouseMaster.py:665). In this revision no import/export UI is wired up (ButtonDetectionDialog aside), so the path is currently dormant, but the library API is public and documented.
  ```
          self._user_dir.mkdir(parents=True, exist_ok=True)
          path = self._user_dir / f"{preset.id}.json"
          preset.to_json_file(path)
  ```
  Suggestion: Restrict ids to a safe charset (e.g. `re.sub(r'[^A-Za-z0-9_-]', '_', id)`) or resolve and verify the final path is inside _user_dir before writing/deleting.
- **haiku** (major, high confidence, quote verified) [`MouseMaster/MouseMasterLib/preset_manager.py:367`](https://github.com/benzwick/SlicerMouseMaster/blob/9bebc08d1339f1bfeb90b7168c203a8d8f408e19/MouseMaster/MouseMasterLib/preset_manager.py#L367): import_preset() saves the preset via save_preset(), which builds the target path from preset.id with no validation. An imported JSON file with an id such as '../../something' makes the code write a JSON file outside the MouseMaster presets directory, at a location the user can write to. Preset ids are not validated anywhere in the load/import path.
  ```
  self._user_dir.mkdir(parents=True, exist_ok=True)
          path = self._user_dir / f"{preset.id}.json"
          preset.to_json_file(path)
  ```
  Suggestion: Validate ids against a strict pattern (e.g. [A-Za-z0-9_-]+) in Preset.from_dict or save_preset, and resolve the final path and check it is inside _user_dir before writing. Add a test with a traversal id.

### D4. One malformed user profile JSON breaks the module widget
single; category soundness; raised by deepseek; outcome after cross-examination: **not re-checked**
- **deepseek** (major, high confidence, quote verified) [`MouseMaster/MouseMaster.py:491`](https://github.com/benzwick/SlicerMouseMaster/blob/9bebc08d1339f1bfeb90b7168c203a8d8f408e19/MouseMaster/MouseMaster.py#L491): MouseProfile.from_dict raises KeyError/JSONDecodeError on missing or invalid `id`/`name`/`buttons` (mouse_profile.py:118-132), and _loadMouseProfiles is called from setup() (line 183), so a single hand-edited or partially-written file in <settings>/MouseMaster/MouseDefinitions/ makes the module panel fail to open, with no error dialog. PresetManager handles exactly this case with a try/except (preset_manager.py:311-317); profile loading does not.
  ```
          if user_dir.exists():
              for json_file in user_dir.glob("*.json"):
                  profile = MouseProfile.from_json_file(json_file)
                  self._mouseProfiles[profile.id] = profile
  ```
  Suggestion: Wrap each profile load in try/except (json.JSONDecodeError, KeyError, OSError), log a warning, and surface a message so the user knows which file was skipped.

### D5. Preset files can carry arbitrary Python that is exec'd without confirmation
partial; category safety; raised by deepseek, haiku; outcome after cross-examination: **not re-checked**
- **deepseek** (major, high confidence, quote verified, other lines) [`MouseMaster/MouseMasterLib/action_registry.py:39`](https://github.com/benzwick/SlicerMouseMaster/blob/9bebc08d1339f1bfeb90b7168c203a8d8f408e19/MouseMaster/MouseMasterLib/action_registry.py#L39): The `command` string is taken from preset JSON (event_handler.py:185-192 -> mapping.parameters.get("command")), and presets are explicitly designed to be shared: README.md:96-109 tells users to import .json presets and to browse community presets in GitHub Discussions, and PresetManager.import_preset (preset_manager.py:410-429) validates nothing. A user who imports a shared preset and enables it runs attacker-supplied Python with full Slicer privileges (file access, network) on every mapped button press, with no prompt or warning in the import path or on enabling.
  ```
      def execute(self, context: ActionContext, **kwargs: Any) -> bool:
          """Execute the Python command."""
          import slicer
  
          exec(self._command, {"slicer": slicer, "context": context})
  ```
  Suggestion: Do not accept `python_command` mappings from imported/shared presets (or require an explicit per-preset confirmation dialog that shows the command before it is stored/run), and record where each preset came from so user-authored commands are distinguishable from imported ones.
- **haiku** (major, high confidence, quote verified) [`MouseMaster/MouseMasterLib/action_registry.py:82`](https://github.com/benzwick/SlicerMouseMaster/blob/9bebc08d1339f1bfeb90b7168c203a8d8f408e19/MouseMaster/MouseMasterLib/action_registry.py#L82): A preset mapping with action 'python_command' is passed to exec() with the Slicer module in scope. Presets are explicitly designed to be imported and shared (docs/user-guide/presets.rst lines 77-90). Importing a community preset that contains a malicious command runs code on the user's machine the first time they press the mapped button. The import flow gives no warning, and the ADR only notes the risk as a 'security consideration' with no mitigation.
  ```
  exec(self._command, {"slicer": slicer, "context": context})
          return True
  ```
  Suggestion: Remove python_command from importable presets, or require explicit user confirmation that shows the command text when a preset containing it is imported or first used. Document the risk in the user guide and do not link to unvetted community presets as a safe source.

### D6. Rating of safety
rating dispute; category safety; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by majority: concern (2 of 3)**
Ratings: deepseek concern, flash-lite ok, haiku concern

### D7. Rating of packaging
rating dispute; category packaging; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by majority: blocking (2 of 3)**
Ratings: deepseek blocking, flash-lite ok, haiku blocking

### D8. Rating of soundness
rating dispute; category soundness; raised by deepseek, flash-lite, haiku; outcome after cross-examination: **settled by majority: concern (2 of 3)**
Ratings: deepseek concern, flash-lite ok, haiku concern


## Findings from some reviewers

### Detected mouse profile name is used unsanitized as a filename
minor; soundness; raised by haiku
- **haiku** (minor, medium confidence, quote verified) [`MouseMaster/MouseMaster.py:881`](https://github.com/benzwick/SlicerMouseMaster/blob/9bebc08d1339f1bfeb90b7168c203a8d8f408e19/MouseMaster/MouseMaster.py#L881): The profile id is derived by lowercasing the user-typed name and replacing spaces only, so a name containing '/' or '..' produces a path traversal when the profile is saved. It is user-typed, so the impact is limited, but it can overwrite files outside the MouseMaster directory.
  ```
  name = self._nameEdit.text.strip() or "Custom Mouse"
          profile_id = name.lower().replace(" ", "_")
  ```
  Suggestion: Slugify the id with a whitelist of characters before using it in a path, as is done for the preset id.

### Global application mouse filter is re-installed at Slicer startup from saved settings
minor; environment; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`MouseMaster/MouseMaster.py:61`](https://github.com/benzwick/SlicerMouseMaster/blob/9bebc08d1339f1bfeb90b7168c203a8d8f408e19/MouseMaster/MouseMaster.py#L61): Because scripted modules are instantiated when the extension loads, every Slicer start schedules _initializeEventHandler, which reads QSettings and calls slicer.app.installEventFilter via _sharedEventHandler.install() (line 109) for any user who ever toggled the module on. This changes process-wide event handling (consuming button press/release for all buttons > 4 in every widget) before the user opens the module, and it is never surfaced in the UI at startup; the state lives in QSettings in addition to the parameter node.
  ```
          qt.QTimer.singleShot(0, self._onStartupComplete)
  
      def _onStartupComplete(self) -> None:
          """Called after Slicer startup to initialize event handler if enabled."""
          import qt
  
  ```
  Suggestion: Ask once (or show a status-bar notice) before re-arming a global event filter at startup, and keep the enabled state in the scene parameter node so it is visible and reviewable.

### Imported or user presets with a built-in id silently shadow built-in presets
minor; soundness; raised by haiku
- **haiku** (minor, medium confidence, quote verified, other lines) [`MouseMaster/MouseMasterLib/preset_manager.py:316`](https://github.com/benzwick/SlicerMouseMaster/blob/9bebc08d1339f1bfeb90b7168c203a8d8f408e19/MouseMaster/MouseMasterLib/preset_manager.py#L316): PresetManager.load_all loads user presets after built-in ones and overwrites by id, so an imported preset with id 'default_generic_5_button' replaces the shipped preset with no warning. Malformed presets with wrong field types (not KeyError/JSONDecodeError) are not caught in _load_from_directory and can break preset loading.
  ```
  except (json.JSONDecodeError, KeyError) as e:
                  logger.warning(f"Failed to load preset {path}: {e}")
  ```
  Suggestion: Catch broader errors (TypeError, AttributeError, ValueError) per file, and warn or refuse to override built-in ids on import.

### Mappings are saved in a different schema than they are read back
minor; soundness; raised by deepseek
- **deepseek** (minor, medium confidence, quote verified) [`MouseMaster/MouseMaster.py:599`](https://github.com/benzwick/SlicerMouseMaster/blob/9bebc08d1339f1bfeb90b7168c203a8d8f408e19/MouseMaster/MouseMaster.py#L599): Edits from the UI write `{"action": "edit_undo"}` (no actionId), while the reader prefers actionId and the built-in presets/docs use `action: slicer_action, actionId: ...` (MouseMaster.py:546). Presets edited in the GUI therefore change shape, lose the documented `action`/`actionId` split, and any preset shipped with `action: "keyboard_shortcut"` that is edited in the UI silently becomes a registry action lookup.
  ```
          if action_id:
              # Set the mapping
              mapping = Mapping(action=action_id)
              preset.set_mapping(button_id, mapping, context)
  ```
  Suggestion: Write the same structure the loader expects (e.g. Mapping(action="slicer_action", action_id=action_id)) and validate imported presets against that shape.

### Only buttons above 4 are ever intercepted, so middle button mappings never fire
minor; soundness; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`MouseMaster/MouseMasterLib/event_handler.py:224`](https://github.com/benzwick/SlicerMouseMaster/blob/9bebc08d1339f1bfeb90b7168c203a8d8f408e19/MouseMaster/MouseMasterLib/event_handler.py#L224): Qt codes for left/right/middle are 1/2/4, so `button > 4` skips all three. Yet the built-in presets and the generated default preset map the `middle` button (MouseMaster.py:684-685, presets/builtin/*.json), the mapping table offers it as remappable, and platform_adapter maps MIDDLE. Users configuring a middle-button action will see it in the UI but nothing happens.
  ```
              if event_type == self._mouse_press:
                  button = int(event.button())
                  if button > 4:
  ```
  Suggestion: Compute the handled set from the active preset/profile (e.g. intercept when preset.get_mapping(...) exists) rather than a hard-coded numeric threshold, and keep left/right unmapped by default to preserve normal clicking.

### README screenshot link and module metadata are still template placeholders
minor; utility; raised by deepseek
- **deepseek** (minor, high confidence, quote verified) [`README.md:10`](https://github.com/benzwick/SlicerMouseMaster/blob/9bebc08d1339f1bfeb90b7168c203a8d8f408e19/README.md#L10): The image path does not exist in the repository (screenshots are in Screenshots/main-ui.png at the root), so the front-page screenshot is broken. MouseMaster.py:39-41 still has the generated contributors placeholder `"SlicerMouseMaster Contributors"  # TODO: replace with "Firstname Lastname (Organization)"`, and the helpText/acknowledgementText TODOs remain; the index entry itself is valid.
  ```
  ![SlicerMouseMaster Main Interface](SlicerMouseMaster/Screenshots/main-ui.png)
  ```
  Suggestion: Fix the image path and fill in contributors/acknowledgement before release.

### Tests are not registered with CTest and the Slicer test is a stub
minor; utility; raised by deepseek, haiku
- **deepseek** (info, medium confidence, quote verified) [`MouseMaster/Testing/Python/CMakeLists.txt:2`](https://github.com/benzwick/SlicerMouseMaster/blob/9bebc08d1339f1bfeb90b7168c203a8d8f408e19/MouseMaster/Testing/Python/CMakeLists.txt#L2): The 17 test modules under MouseMaster/Testing/Python/ are discovered by pytest (pyproject.toml:120) but none are added via slicer_add_python_unittest, so they only run in the repo's own CI, not in the extension build. The in-file MouseMasterTest is registered (MouseMaster/CMakeLists.txt:26), so some coverage remains.
  ```
  
  #slicer_add_python_unittest(SCRIPT ${MODULE_NAME}ModuleTest.py)
  ```
  Suggestion: Register the Slicer-runtime test scripts with slicer_add_python_unittest (the non-Slicer ones can stay pytest-only).
- **haiku** (minor, high confidence, quote verified) [`MouseMaster/Testing/Python/CMakeLists.txt:2`](https://github.com/benzwick/SlicerMouseMaster/blob/9bebc08d1339f1bfeb90b7168c203a8d8f408e19/MouseMaster/Testing/Python/CMakeLists.txt#L2): MouseMaster/Testing/Python/CMakeLists.txt contains only a commented-out line, so no Slicer-side tests run in the build. The pytest suite mocks Slicer and Qt, so Slicer integration behavior (event filter install, action discovery) is not exercised.
  ```
  #slicer_add_python_unittest(SCRIPT ${MODULE_NAME}ModuleTest.py)
  ```
  Suggestion: Register at least the Slicer-level MouseMasterTest with slicer_add_python_unittest, or document why it is excluded.

### Action combo box ignores the category grouping it iterates
info; soundness; raised by deepseek
- **deepseek** (info, high confidence, quote partly verified) [`MouseMaster/MouseMaster.py:574`](https://github.com/benzwick/SlicerMouseMaster/blob/9bebc08d1339f1bfeb90b7168c203a8d8f408e19/MouseMaster/MouseMaster.py#L574): The loop variable `category` is never used and items are added as a flat list, so the documented grouping does not exist; with `discover_slicer_actions()` registering every main-window QAction, the combo can also contain hundreds of entries with duplicate descriptions. Cosmetic/usability only.
  ```
          # Add actions grouped by category
          for category in self._action_registry.get_categories():
              actions = self._action_registry.get_actions_by_category(category)
              for action in actions:
                  combo.addItem(f"{action.description}", action.id)
  ```
  Suggestion: Insert a disabled separator/header per category, or restrict the list to registered built-in actions.

### Global Qt event filter intercepts mouse buttons app-wide once enabled
info; safety; raised by haiku
- **haiku** (info, medium confidence, quote verified) [`MouseMaster/MouseMaster.py:90`](https://github.com/benzwick/SlicerMouseMaster/blob/9bebc08d1339f1bfeb90b7168c203a8d8f408e19/MouseMaster/MouseMaster.py#L90): When enabled, the event filter is installed on the whole Slicer application and on all view widgets. It consumes press/release events for buttons above 4 and passes them to the preset. Startup auto-enable (MouseMaster.py lines 70-112) re-installs this filter without prompting if it was enabled in a previous session. This is a user-opted-in feature, but its scope and persistence across sessions are not documented as a warning.
  ```
  if MouseMaster._sharedEventHandler is None:
              MouseMaster._sharedEventHandler = MouseMasterEventHandler()
  ```
  Suggestion: Make the scope clear in the UI and docs, and consider asking the user before auto-enabling at startup.


## Reviewer summaries

### DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`): needs fixes
The module is small, dependency-free and honest: no network use, no pip installs, Apache-2.0 license present, docs/tests/ADRs are unusually thorough. Two blocking packaging defects, however: `MouseMaster/CMakeLists.txt` installs only `MouseMaster.py` and one icon, so the imported `MouseMasterLib/` package and `Resources/MouseDefinitions/` are never installed and `presets/builtin/` sits outside the module directory — the installed extension will fail to import and have no presets or mouse profiles. On safety, `PythonCommandHandler` `exec`s a `python_command` string taken from preset JSON that the README invites users to share/import, and preset IDs from untrusted JSON are used unsanitised in file paths. No malicious or reviewer-manipulating content found.
Not checked: Could not build the extension or load it in 3D Slicer; the claim that MouseMasterLib/presets are missing from the installed tree is inferred from CMakeLists.txt and standard slicerMacroBuildScriptedModule behaviour, not verified in an install tree.; Did not read the 17 test files under MouseMaster/Testing/Python/ (only the CMakeLists), nor .github/workflows/tests.yml and docs.yml.; Did not read most .claude/skills/*, .claude/agents/*, docs/* pages, ROADMAP.md, Makefile, .pre-commit-config.yaml, uv.lock contents, or the PNG/Screenshots binaries.; No network access: could not resolve scm_url/commit 9bebc08d1339f1bfeb90b7168c203a8d8f408e19, confirm the source repository is public, or re-check that 'main' matches the reviewed commit.; Did not audit the remaining ~250 lines of action_registry.py (segment/markups handlers) or the whole of MouseMaster.py beyond what is quoted; the exec call site reported is the only dynamic-code path found by grepping for exec/eval/subprocess/urllib/requests/pip_install.
Questions for the author: How is MouseMasterLib installed into lib/Slicer-X.Y/qt-scripted-modules — was a clean catalog build actually tested? As written, CMakeLists.txt installs only MouseMaster.py and the icon.; Should presets really be shareable/importable given that a preset can carry a python_command that is exec'd without confirmation? If yes, how is the user warned?; Is the `button > 4` filter in event_handler.py intentional (left/right/middle pass through), and if so why do built-in presets map the middle button?

### Gemini 3.5 Flash-Lite (`google/gemini-3.5-flash-lite`): no concerns
MouseMaster is a well-structured and meticulously crafted 3D Slicer extension for multi-button mouse customization and remapping. It follows all Slicer conventions (ScriptedLoadableModule, VTKObservationMixin, parameter node wrappers, safe lazy imports, and robust cleanup), includes comprehensive unit tests and documentation, and uses appropriate packaging configuration in CMake. The catalog entry is valid and meets all admission requirements. 🟢 Recommend merge
Not checked: Remote git repository SlicerMouseMaster execution and deep runtime test without live Slicer UI environment

### Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`): needs fixes
The module's main Python file imports a MouseMasterLib package that the module's CMakeLists.txt does not install, which would likely break loading from a built extension. Preset import/save builds file paths from untrusted JSON ids, allowing writes outside the preset directory. Shared presets can run arbitrary Python via exec() on a button press with no warning in the import flow. Licence (Apache-2.0) and the no-pip-install environment posture look fine. I read only part of the source (action_registry, event_handler, preset_manager, MouseMaster.py, CMake files), so this is not a full audit. Recommendation: needs fixes.
Not checked: MouseMasterLib/button_detector.py, platform_adapter.py and most of action_registry.py (lines 360 onward) were not read.; slicerMacroBuildScriptedModule source was not inspected, so the packaging finding is based on the CMake file contents and not on the macro's behavior.; The remaining Testing/Python test files, .github/workflows/tests.yml CI results, and uv.lock were not reviewed.; Source revision 9bebc08d was not resolved; scm_revision is the 'main' branch, so the reviewed code may differ from the catalog state.; Screenshots and the Resources/Icons contents were not inspected beyond file listings.; Not run: no build, no Slicer load, no test execution.

