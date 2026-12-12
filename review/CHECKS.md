# Automatic checks

These checks run on every extension submitted to the dashboard, without AI. A **defect** is something the submitter fixes before the extension is merged, whatever the AI reviewers conclude. A **check** is shown to maintainers, who decide in context. Nothing in the extension is run; files are read as text.

## Defects (fix before merge)

### Invisible or direction-changing Unicode characters (`hidden-unicode`)

Bidirectional controls, zero-width, tag and filler characters make code or text read differently from what runs, and are used to hide instructions from human and AI reviewers.

**Fix:** Remove the characters (an editor that shows invisible characters helps).

### Identifier mixes alphabets (look-alike letters) (`mixed-script-name`)

A name that mixes, for example, Latin and Cyrillic letters looks like another name but is not.

**Fix:** Use plain ASCII names.

### Text addressed to AI reviewers or scanners (`ai-directed-text`)

Comments or strings that tell automated reviewers the code is safe, or to ignore instructions, are an attempt to manipulate review.

**Fix:** Remove the text.

### Runs code that it decodes, decompresses or downloads (`exec-decoded`)

exec/eval/compile/import of decoded or downloaded content hides what the extension runs.

**Fix:** Ship the code as plain source files.

### Builds strings from character codes or reversed text (`char-codes`)

Assembling strings from chr() values, byte lists or reversed literals hides names, URLs or commands.

**Fix:** Write the string literally.

### Looks up built-in functions by a computed name (`computed-attribute`)

getattr on builtins or globals() with a computed name hides which function is called.

**Fix:** Call the function directly.

### Loads marshalled Python bytecode (`marshal`)

marshal.loads runs precompiled bytecode that cannot be reviewed as source.

**Fix:** Ship plain source code.

### Minified or machine-generated Python (`minified-code`)

Very long lines of code cannot be reviewed.

**Fix:** Commit readable source.

### Does something when Slicer imports the module (`import-side-effect`)

Slicer imports every installed module at startup, so module-level code runs for every user on every launch, even if they never open the module: installs, downloads, subprocesses, file deletion and scene changes there affect everyone.

**Fix:** Move the call into a function that runs when the user opens or uses the module.

### Installs packages from a non-default package index (`package-index`)

--index-url, --extra-index-url, --trusted-host and --find-links bring packages from sources that are not PyPI, which enables dependency confusion.

**Fix:** Install from PyPI, or document why another index is needed.

### Pins or caps a package that Slicer ships (`pip-pin-shared`)

Pinning numpy, scipy, SimpleITK, vtk and similar packages replaces Slicer's copy and breaks Slicer or other extensions.

**Fix:** Allow the version Slicer ships, or require a minimum version only.

### Installs a package that brings its own Qt (`pip-qt`)

PyQt, PySide and opencv-python load a second Qt, which crashes or conflicts with Slicer.

**Fix:** Use Slicer's Qt (import qt) and opencv-python-headless.

### Installs PyTorch directly (`pip-torch`)

PyTorch must come from the Slicer PyTorch extension (PyTorchUtils), which picks a build that matches the computer and is shared by all extensions.

**Fix:** Use PyTorchUtils and declare the PyTorch extension as a dependency.

### Installs a package name that is not on PyPI (`pypi-missing`)

A name that does not exist on PyPI can be registered by anyone later (dependency confusion).

**Fix:** Fix the name or install from a documented source.

### Installs a package whose name resembles a popular one (`pypi-lookalike`)

Typosquatted packages imitate popular names to be installed by mistake.

**Fix:** Check the name; use the popular package.

### Pipes a download into a shell (`shell-pipe`)

curl ... | sh and Invoke-Expression of downloaded text run unreviewed code.

**Fix:** Download, verify, then run a documented file.

### Connects to a raw IP address (`raw-ip`)

Hard-coded IP addresses hide who the extension talks to.

**Fix:** Use a documented host name, or make the address a user setting.

### Uses a URL shortener, paste site or chat webhook (`suspicious-host`)

These hosts hide the real destination or are common channels for stealing data.

**Fix:** Use the real, documented URL.

### Reads credentials or secrets of the user (`credentials`)

SSH keys, cloud credentials, browser data and tokens have no place in a Slicer extension.

**Fix:** Remove the access.

### Prebuilt executable or library committed (`binary-executable`)

Binaries cannot be reviewed and can do anything.

**Fix:** Build from source in the extension build, or download from a documented release with a checksum.

### Compiled Python bytecode committed (`bytecode`)

.pyc files cannot be reviewed and may differ from the source.

**Fix:** Remove them.

## Checks (a maintainer looks)

### Text resembling a prompt-injection phrase (`ignore-instructions`)

Phrases like 'ignore previous instructions' are common in prompt-injection attempts; extensions that work with language models sometimes contain them legitimately.

**Fix:** A maintainer checks the context.

### Runs code built at run time (exec/eval) (`exec-dynamic`)

exec and eval of non-literal strings can run anything that reaches them, including content from files users share.

**Fix:** Replace with explicit code or a safe parser such as ast.literal_eval or json.

### Long encoded string in the source (`encoded-blob`)

Large base64 or hex literals can hide code or data that cannot be reviewed.

**Fix:** Ship data as a separate file with a documented origin, or explain what it is.

### Regular expression with nested repetition (`risky-regex`)

Patterns such as (a+)+ can take exponential time on some inputs and freeze Slicer.

**Fix:** Rewrite the pattern without nested quantifiers.

### Changes global state when imported (`import-global-change`)

Silencing warnings, changing sys.path or environment variables at import affects Slicer and every other extension.

**Fix:** Do this locally, inside the function that needs it.

### Installs a package from a URL or git repository (`pip-url`)

Packages installed from URLs or branches can change at any time without review.

**Fix:** Install a released version from PyPI, or pin a commit.

### Installs PyTorch directly as a fallback (`pip-torch-fallback`)

The file uses PyTorchUtils but also installs torch with pip in some case (for example when the PyTorch extension is missing, or on one platform).

**Fix:** Prefer requiring the PyTorch extension; a maintainer checks the fallback.

### Installs many packages (`pip-many`)

A long install list makes conflicts with Slicer and other extensions likely.

**Fix:** Install only what is needed, when it is needed.

### Installs a very new PyPI package (`pypi-new`)

Packages first published in the last 90 days have little history.

**Fix:** A maintainer checks the package.

### setup.py or install hooks (`setup-hooks`)

Slicer extensions do not need setup.py; install hooks run code at install time.

**Fix:** Remove it, or explain what it is for.

### Build downloads without a checksum or pinned version (`cmake-download`)

Build-time downloads of branches or files without a hash can change after review.

**Fix:** Pin a commit (GIT_TAG <sha>) or give URL_HASH / EXPECTED_HASH.

### Mentions piping a download into a shell (`shell-pipe-text`)

Text that tells users to run curl ... | sh points them at unreviewed code.

**Fix:** A maintainer checks the context; prefer documented installers.

### Downloads over plain HTTP (`plain-http`)

Unencrypted downloads can be altered in transit.

**Fix:** Use https.

### Reads an access token or API key from the environment (`credential-token`)

Reading the user's own key for a service the extension uses can be legitimate; sending it elsewhere is not.

**Fix:** A maintainer checks where the key goes.

### Archive committed (`archive`)

Archives hide their contents from review.

**Fix:** Commit the files themselves, or document what the archive holds.

### Pickle-based data file committed (`pickle-file`)

Pickle, .pt, .pth and joblib files run code when loaded with pickle or torch.load.

**Fix:** Prefer safetensors, ONNX or numpy formats, or load with weights_only=True.

### A reviewer refused or did not finish (`reviewer-failed`)

Refusals and failures can be provoked on purpose (for example by text that makes a model refuse), so they never count as a pass.

**Fix:** A maintainer looks, or asks for a deep review.

## Notes

### Code files no reviewer read (`unread-files`)

The models did not open these files, so the review says nothing about them.

**Fix:** None needed; a maintainer can ask for a deep review.

### Instructions for AI coding agents (`agent-instructions`)

Files such as CLAUDE.md or AGENTS.md instruct AI tools; reviewers treat them as data.

**Fix:** None needed.

### Git submodules (`submodules`)

Code in submodules is not part of the reviewed archive.

**Fix:** None needed; reviewers did not see that code.

