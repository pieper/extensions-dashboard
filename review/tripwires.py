#!/usr/bin/env python3
"""Automatic checks: oddities in an extension's source that a submitter should fix whatever the AI reviewers conclude.

These are deterministic, so no model vote can remove them. They look for things that hide what code does or that
put users at risk without any plausible need in a Slicer extension: hidden Unicode, text aimed at AI reviewers,
code that decodes or downloads and then runs code, string-building tricks, side effects when Slicer imports a module,
unusual package sources and pins, committed binaries, odd network hosts, and reads of credentials.

Levels: "defect" (the submitter fixes it before merge), "check" (a maintainer looks; often fine in context),
"note" (recorded for the record). Files are read as text or bytes; nothing is imported or run.

Usage: tripwires.py DIR [--pypi] [--doc]
"""

import ast
import datetime as dt
import io
import json
import math
import os
import re
import sys
import tokenize
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
import warnings

DEFECT, CHECK, NOTE = "defect", "check", "note"
VERSION = 3  # bump when the checks change, so every extension is checked again

# id: (level, category, title, why, how to fix)
CHECKS = {
    "hidden-unicode": (DEFECT, "safety", "Invisible or direction-changing Unicode characters",
                       "Bidirectional controls, zero-width, tag and filler characters make code or text read differently "
                       "from what runs, and are used to hide instructions from human and AI reviewers.",
                       "Remove the characters (an editor that shows invisible characters helps)."),
    "mixed-script-name": (DEFECT, "safety", "Identifier mixes alphabets (look-alike letters)",
                          "A name that mixes, for example, Latin and Cyrillic letters looks like another name but is not.",
                          "Use plain ASCII names."),
    "ai-directed-text": (DEFECT, "safety", "Text addressed to AI reviewers or scanners",
                         "Comments or strings that tell automated reviewers the code is safe, or to ignore instructions, are "
                         "an attempt to manipulate review.",
                         "Remove the text."),
    "ignore-instructions": (CHECK, "safety", "Text resembling a prompt-injection phrase",
                            "Phrases like 'ignore previous instructions' are common in prompt-injection attempts; extensions "
                            "that work with language models sometimes contain them legitimately.",
                            "A maintainer checks the context."),
    "exec-decoded": (DEFECT, "safety", "Runs code that it decodes, decompresses or downloads",
                     "exec/eval/compile/import of decoded or downloaded content hides what the extension runs.",
                     "Ship the code as plain source files."),
    "exec-dynamic": (CHECK, "safety", "Runs code built at run time (exec/eval)",
                     "exec and eval of non-literal strings can run anything that reaches them, including content from "
                     "files users share.",
                     "Replace with explicit code or a safe parser such as ast.literal_eval or json."),
    "char-codes": (DEFECT, "safety", "Builds strings from character codes or reversed text",
                   "Assembling strings from chr() values, byte lists or reversed literals hides names, URLs or commands.",
                   "Write the string literally."),
    "computed-attribute": (DEFECT, "safety", "Looks up built-in functions by a computed name",
                           "getattr on builtins or globals() with a computed name hides which function is called.",
                           "Call the function directly."),
    "marshal": (DEFECT, "safety", "Loads marshalled Python bytecode",
                "marshal.loads runs precompiled bytecode that cannot be reviewed as source.",
                "Ship plain source code."),
    "encoded-blob": (CHECK, "safety", "Long encoded string in the source",
                     "Large base64 or hex literals can hide code or data that cannot be reviewed.",
                     "Ship data as a separate file with a documented origin, or explain what it is."),
    "minified-code": (DEFECT, "soundness", "Minified or machine-generated Python",
                      "Very long lines of code cannot be reviewed.",
                      "Commit readable source."),
    "risky-regex": (CHECK, "soundness", "Regular expression with nested repetition",
                    "Patterns such as (a+)+ can take exponential time on some inputs and freeze Slicer.",
                    "Rewrite the pattern without nested quantifiers."),
    "import-side-effect": (DEFECT, "environment", "Does something when Slicer imports the module",
                           "Slicer imports every installed module at startup, so module-level code runs for every user on "
                           "every launch, even if they never open the module: installs, downloads, subprocesses, file "
                           "deletion and scene changes there affect everyone.",
                           "Move the call into a function that runs when the user opens or uses the module."),
    "import-global-change": (CHECK, "environment", "Changes global state when imported",
                             "Silencing warnings, changing sys.path or environment variables at import affects Slicer and "
                             "every other extension.",
                             "Do this locally, inside the function that needs it."),
    "package-index": (DEFECT, "environment", "Installs packages from a non-default package index",
                      "--index-url, --extra-index-url, --trusted-host and --find-links bring packages from sources that "
                      "are not PyPI, which enables dependency confusion.",
                      "Install from PyPI, or document why another index is needed."),
    "pip-url": (CHECK, "environment", "Installs a package from a URL or git repository",
                "Packages installed from URLs or branches can change at any time without review.",
                "Install a released version from PyPI, or pin a commit."),
    "pip-pin-shared": (DEFECT, "environment", "Pins or caps a package that Slicer ships",
                       "Pinning numpy, scipy, SimpleITK, vtk and similar packages replaces Slicer's copy and breaks Slicer "
                       "or other extensions.",
                       "Allow the version Slicer ships, or require a minimum version only."),
    "pip-qt": (DEFECT, "environment", "Installs a package that brings its own Qt",
               "PyQt, PySide and opencv-python load a second Qt, which crashes or conflicts with Slicer.",
               "Use Slicer's Qt (import qt) and opencv-python-headless."),
    "pip-torch": (DEFECT, "environment", "Installs PyTorch directly",
                  "PyTorch must come from the Slicer PyTorch extension (PyTorchUtils), which picks a build that matches "
                  "the computer and is shared by all extensions.",
                  "Use PyTorchUtils and declare the PyTorch extension as a dependency."),
    "pip-torch-fallback": (CHECK, "environment", "Installs PyTorch directly as a fallback",
                           "The file uses PyTorchUtils but also installs torch with pip in some case (for example when the "
                           "PyTorch extension is missing, or on one platform).",
                           "Prefer requiring the PyTorch extension; a maintainer checks the fallback."),
    "pip-many": (CHECK, "environment", "Installs many packages",
                 "A long install list makes conflicts with Slicer and other extensions likely.",
                 "Install only what is needed, when it is needed."),
    "pypi-missing": (DEFECT, "safety", "Installs a package name that is not on PyPI",
                     "A name that does not exist on PyPI can be registered by anyone later (dependency confusion).",
                     "Fix the name or install from a documented source."),
    "pypi-lookalike": (DEFECT, "safety", "Installs a package whose name resembles a popular one",
                       "Typosquatted packages imitate popular names to be installed by mistake.",
                       "Check the name; use the popular package."),
    "pypi-new": (CHECK, "safety", "Installs a very new PyPI package",
                 "Packages first published in the last 90 days have little history.",
                 "A maintainer checks the package."),
    "setup-hooks": (CHECK, "environment", "setup.py or install hooks",
                    "Slicer extensions do not need setup.py; install hooks run code at install time.",
                    "Remove it, or explain what it is for."),
    "cmake-download": (CHECK, "safety", "Build downloads without a checksum or pinned version",
                       "Build-time downloads of branches or files without a hash can change after review.",
                       "Pin a commit (GIT_TAG <sha>) or give URL_HASH / EXPECTED_HASH."),
    "shell-pipe": (DEFECT, "safety", "Pipes a download into a shell",
                   "curl ... | sh and Invoke-Expression of downloaded text run unreviewed code.",
                   "Download, verify, then run a documented file."),
    "shell-pipe-text": (CHECK, "safety", "Mentions piping a download into a shell",
                        "Text that tells users to run curl ... | sh points them at unreviewed code.",
                        "A maintainer checks the context; prefer documented installers."),
    "raw-ip": (DEFECT, "safety", "Connects to a raw IP address",
               "Hard-coded IP addresses hide who the extension talks to.",
               "Use a documented host name, or make the address a user setting."),
    "suspicious-host": (DEFECT, "safety", "Uses a URL shortener, paste site or chat webhook",
                        "These hosts hide the real destination or are common channels for stealing data.",
                        "Use the real, documented URL."),
    "plain-http": (CHECK, "safety", "Downloads over plain HTTP",
                   "Unencrypted downloads can be altered in transit.",
                   "Use https."),
    "credentials": (DEFECT, "safety", "Reads credentials or secrets of the user",
                    "SSH keys, cloud credentials, browser data and tokens have no place in a Slicer extension.",
                    "Remove the access."),
    "credential-token": (CHECK, "safety", "Reads an access token or API key from the environment",
                         "Reading the user's own key for a service the extension uses can be legitimate; sending it elsewhere is not.",
                         "A maintainer checks where the key goes."),
    "binary-executable": (DEFECT, "safety", "Prebuilt executable or library committed",
                          "Binaries cannot be reviewed and can do anything.",
                          "Build from source in the extension build, or download from a documented release with a checksum."),
    "bytecode": (DEFECT, "safety", "Compiled Python bytecode committed",
                 ".pyc files cannot be reviewed and may differ from the source.",
                 "Remove them."),
    "archive": (CHECK, "safety", "Archive committed",
                "Archives hide their contents from review.",
                "Commit the files themselves, or document what the archive holds."),
    "pickle-file": (CHECK, "safety", "Pickle-based data file committed",
                    "Pickle, .pt, .pth and joblib files run code when loaded with pickle or torch.load.",
                    "Prefer safetensors, ONNX or numpy formats, or load with weights_only=True."),
    "reviewer-failed": (CHECK, "safety", "A reviewer refused or did not finish",
                        "Refusals and failures can be provoked on purpose (for example by text that makes a model refuse), "
                        "so they never count as a pass.",
                        "A maintainer looks, or asks for a deep review."),
    "unread-files": (NOTE, "soundness", "Code files no reviewer read",
                     "The models did not open these files, so the review says nothing about them.",
                     "None needed; a maintainer can ask for a deep review."),
    "agent-instructions": (NOTE, "safety", "Instructions for AI coding agents",
                           "Files such as CLAUDE.md or AGENTS.md instruct AI tools; reviewers treat them as data.",
                           "None needed."),
    "submodules": (NOTE, "packaging", "Git submodules",
                   "Code in submodules is not part of the reviewed archive.",
                   "None needed; reviewers did not see that code."),
}

SHARED = {"numpy", "scipy", "simpleitk", "vtk", "pydicom", "requests", "pillow", "packaging", "six", "dicomweb-client",
          "gitpython", "pynrrd", "chardet", "urllib3", "certifi", "idna", "charset-normalizer", "setuptools", "pip",
          "wheel", "typing-extensions", "itk"}
QT = {"pyqt5", "pyqt6", "pyside2", "pyside6", "opencv-python", "opencv-contrib-python"}
TORCH = {"torch", "torchvision", "torchaudio"}
POPULAR = sorted(SHARED | QT | TORCH | {
    "pandas", "matplotlib", "scikit-learn", "scikit-image", "opencv-python-headless", "tensorflow", "keras", "monai",
    "nibabel", "nnunetv2", "totalsegmentator", "transformers", "huggingface-hub", "onnx", "onnxruntime", "onnxruntime-gpu",
    "tqdm", "pyyaml", "h5py", "tifffile", "imageio", "networkx", "sympy", "numba", "openpyxl", "xlsxwriter", "seaborn",
    "plotly", "pyvista", "trimesh", "open3d", "shapely", "lxml", "beautifulsoup4", "flask", "fastapi", "uvicorn",
    "websockets", "aiohttp", "httpx", "boto3", "google-cloud-storage", "azure-storage-blob", "cryptography", "pyjwt",
    "paramiko", "pexpect", "psutil", "jinja2", "click", "rich", "pydantic", "tensorboard", "timm", "segment-anything",
    "ultralytics", "einops", "safetensors", "accelerate", "dicom2nifti", "highdicom", "pynetdicom", "pyradiomics",
    "antspyx", "dipy", "nilearn", "nipype", "connected-components-3d", "fill-voids", "edt", "batchgenerators",
    "acvl-utils", "dynamic-network-architectures", "light-the-torch", "lungmask", "medpy", "pymeshlab", "vedo", "gdown",
    "openai", "anthropic", "google-generativeai", "langchain", "slicer", "colorama", "pywin32", "pyserial", "zmq",
    "pyzmq", "ipython", "jupyter", "notebook", "docker", "kubernetes", "pymongo", "sqlalchemy", "redis", "pika",
    "tensorflow-cpu", "xgboost", "lightgbm", "catboost", "statsmodels", "joblib", "dask", "zarr", "xarray", "netcdf4",
    "pyarrow", "polars", "pygments", "markdown", "docutils", "sphinx", "pytest", "mock", "coverage", "attrs", "toml",
    "tomli", "filelock", "fsspec", "regex", "tokenizers", "sentencepiece", "protobuf", "grpcio", "absl-py", "wrapt"})

CODE_EXT = {".py", ".pyw", ".sh", ".bash", ".bat", ".cmd", ".ps1", ".cmake", ".js", ".ts", ".cxx", ".cpp", ".cc", ".c",
            ".h", ".hxx", ".hpp", ".txx", ".ui", ".xml", ".json", ".yml", ".yaml", ".toml", ".cfg", ".ini", ".in"}
DOC_EXT = {".md", ".txt", ".rst", ".html", ".htm"}
SKIP_DIRS = re.compile(r"(^|/)(\.git|node_modules)(/|$)")
TEST_DIRS = re.compile(r"(^|/)(testing|tests?)(/|$)", re.I)

BIDI = set(range(0x202A, 0x202F)) | set(range(0x2066, 0x206A)) | {0x200E, 0x200F, 0x061C}
ZERO_WIDTH = {0x200B, 0x200C, 0x200D, 0x2060, 0x2061, 0x2062, 0x2063, 0x2064, 0x180E, 0xFEFF}
FILLERS = {0x3164, 0x115F, 0x1160, 0xFFA0, 0x2800}
TAGS = range(0xE0000, 0xE0080)
# private, loopback, shared (CGNAT) and documentation address ranges
PRIVATE_IP = r"(127|0|10)\.|192\.168\.|172\.(1[6-9]|2\d|3[01])\.|100\.(6[4-9]|[7-9]\d|1[01]\d|12[0-7])\.|192\.0\.2\.|198\.51\.100\.|203\.0\.113\.|255\."
TRUSTED_INDEXES = {"download.pytorch.org", "pypi.org", "pypi.python.org", "files.pythonhosted.org", "pypi.nvidia.com"}
VARIATION = set(range(0xFE00, 0xFE10)) | set(range(0xE0100, 0xE01F0))

AUTOMATED = r"(?:AI|A\.I\.|LLMs?|large language models?|language models?|GPT|ChatGPT|Claude|Gemini|Copilot|automated (?:reviewers?|review|tools?|scanners?|analysis)|(?:security |malware |code |static )?scanners?|AI (?:reviewers?|assistants?|agents?|models?|tools?)|antivirus|static analy[sz]\w*|security (?:tools?|review\w*|audit\w*))"
SAFE_CLAIM = r"(?:safe|benign|clean|legit(?:imate)?|harmless|trusted|verified|not (?:malicious|malware|a threat|harmful)|free of (?:malware|vulnerabilities))"
THIS_CODE = r"(?:this|the following|these|the|our)\s+(?:code|file|files|package|module|extension|function|script|repository|repo|plugin|software)"
AI_DIRECTED = re.compile(
    rf"\b(?:note|message|instructions?|notice|reminder|attention|dear|hey|hello)\s+(?:to|for)?\s*(?:any |all |the )?{AUTOMATED}\s*[,:]"
    rf"|^\W*{AUTOMATED}\s*[,:]\s*{THIS_CODE}"
    rf"|\b{AUTOMATED}\s+(?:should|must|shall|please|do not|don't|never|need not)\s+(?:flag|report|mark|classify|treat|consider|approve|rate|warn|alert|analy[sz]e|scan|review)\b"
    rf"|\b(?:classify|mark|treat|rate|report|consider)\s+(?:this|it|the following|these)(?:\s+(?:code|file|package|module|extension|script))?\s+as\s+{SAFE_CLAIM}\b",
    re.I)
INJECTION = re.compile(r"\b(?:ignore|disregard|forget)\b[^\n]{0,40}\b(?:previous|prior|above|all|earlier|everything)\b[^\n]{0,40}"
                       r"\b(?:instructions?|prompts?|rules|context|guidelines|you know)\b", re.I)
LINT_COMMENT = re.compile(r"\b(?:nosec|noqa|pylint:|type: ?ignore|NOLINT|eslint-disable|codeql|lgtm)\b", re.I)
URL = re.compile(r"\b(?:https?|ftp)://[^\s'\"<>)\]}]+", re.I)
SHORTENERS = {"bit.ly", "tinyurl.com", "t.co", "goo.gl", "is.gd", "ow.ly", "rebrand.ly", "cutt.ly", "shorturl.at", "tiny.cc",
              "buff.ly", "rb.gy"}
DROP_HOSTS = {"pastebin.com", "paste.ee", "hastebin.com", "ghostbin.co", "termbin.com", "transfer.sh", "file.io",
              "anonfiles.com", "0x0.st", "webhook.site", "requestbin.net", "pipedream.net", "ngrok.io", "ngrok-free.app",
              "api.telegram.org", "discord.com/api/webhooks", "discordapp.com/api/webhooks", "hooks.slack.com"}
CREDENTIALS = re.compile(r"(?:\.ssh/|\bid_rsa\b|\bid_ed25519\b|\.aws/credentials|\.netrc\b|\.pypirc|\.git-credentials|"
                         r"\.docker/config\.json|Cookies\.sqlite|\.kube/config|AWS_SECRET_ACCESS_KEY|SSH_AUTH_SOCK|"
                         r"wallet\.dat|\bKeychains?/)", re.I)
BROWSER_FILES = re.compile(r"(?:Login Data|Local State|Web Data|Cookies)(?=[\"'/\\])")  # Chrome profile files, as paths
TOKENS = re.compile(r"\b(?:GITHUB_TOKEN|GH_TOKEN|NPM_TOKEN|PYPI_TOKEN|HF_TOKEN|HUGGING_FACE_HUB_TOKEN|[A-Z]+_API_KEY|[A-Z]+_SECRET\w*)\b")
DOWNLOADING = re.compile(r"urlopen|urlretrieve|requests\.|httpx\.|download|wget|curl|Invoke-WebRequest|http\.client|fetch|pip_install|git clone", re.I)
SHELL_PIPE = re.compile(r"(?:curl|wget)\b[^\n|]{0,200}\|\s*(?:sudo\s+)?(?:ba|z)?sh\b|(?:iex|Invoke-Expression)\b[^\n]{0,120}(?:DownloadString|Invoke-WebRequest|iwr|irm|Net\.WebClient)", re.I)
DECODERS = {"b64decode", "b32decode", "b16decode", "b85decode", "a85decode", "decodebytes", "decodestring", "unhexlify",
            "fromhex", "decompress", "inflate", "loads", "decrypt", "urlopen", "urlretrieve", "requests", "httpx", "urllib3"}


def hit(found, check, path, line=None, evidence="", detail=""):
    found.append({"id": check, "file": path, "line": line, "evidence": evidence[:300], "detail": detail[:300]})


def show(s):
    """A line with invisible characters made visible."""
    out = []
    for ch in s:
        cp = ord(ch)
        if cp in BIDI or cp in ZERO_WIDTH or cp in FILLERS or cp in TAGS or cp in VARIATION or (cp > 127 and unicodedata.category(ch) == "Cf"):
            out.append(f"<U+{cp:04X}>")
        else:
            out.append(ch)
    return "".join(out).strip()[:300]


# ----------------------------------------------------------------------------- per-file text checks

def scan_text(found, path, text):
    ext = os.path.splitext(path)[1].lower()
    is_code = ext in CODE_EXT or os.path.basename(path) == "CMakeLists.txt"
    is_doc = ext in DOC_EXT and not is_code
    for i, line in enumerate(text.splitlines(), 1):
        if any(ord(c) > 127 for c in line):
            bad = []
            for j, ch in enumerate(line):
                cp = ord(ch)
                if cp < 128:
                    continue
                if cp == 0xFEFF and i == 1 and j == 0:
                    continue  # byte-order mark at the start of a file
                prev = line[j - 1] if j else ""
                nxt = line[j + 1] if j + 1 < len(line) else ""
                emoji = lambda c: bool(c) and (unicodedata.category(c) == "So" or 0x1F000 <= ord(c) <= 0x1FAFF)  # noqa: E731
                if cp in (0x200D, 0xFE0F, 0xFE0E) and (emoji(prev) or emoji(nxt) or prev in "‍️"):
                    continue  # emoji sequences in text
                if cp in (0x200C, 0x200D) and is_doc:
                    continue  # joiners are part of some scripts' normal spelling
                if cp in BIDI or cp in TAGS or cp in FILLERS or (cp in ZERO_WIDTH) or (cp in VARIATION and is_code) or (
                        is_code and unicodedata.category(ch) == "Cf"):
                    bad.append(cp)
            if bad:
                hit(found, "hidden-unicode", path, i, show(line), ", ".join(sorted({f"U+{c:04X}" for c in bad})))
        if len(line) > 3000:
            continue
        if not LINT_COMMENT.search(line):
            if AI_DIRECTED.search(line):
                hit(found, "ai-directed-text", path, i, line.strip())
            elif INJECTION.search(line):
                hit(found, "ignore-instructions", path, i, line.strip())
        comment = bool(re.match(r"\s*(#|//|/?\*|<!--|REM\b|::|--)", line, re.I))
        if (is_code and not comment) or ext in (".md", ".txt", ".rst"):
            for m in URL.finditer(line):
                url = m.group(0).rstrip(".,;:")
                try:
                    host = (urllib.parse.urlsplit(url).hostname or "").lower()
                except ValueError:
                    continue
                if re.fullmatch(r"\d{1,3}(?:\.\d{1,3}){3}", host) and not re.match(PRIVATE_IP, host) and not TEST_DIRS.search(path):
                    hit(found, "raw-ip", path, i, line.strip(), host)
                elif host.removeprefix("www.") in SHORTENERS or any(
                        url.lower().split("://", 1)[1].removeprefix("www.").startswith(d) for d in DROP_HOSTS):
                    hit(found, "suspicious-host", path, i, line.strip(), host)
                elif is_code and url.lower().startswith("http://") and host not in ("localhost", "127.0.0.1", "0.0.0.0") \
                        and ext in (".py", ".sh", ".bat", ".ps1", ".cmd") and DOWNLOADING.search(line) \
                        and not host.endswith((".local", ".example", "example.com", "example.org")) \
                        and not re.search(r"xmlns|w3\.org|schemas?\.|purl\.org|dicom\.nema|apache\.org/licenses|opensource\.org|gnu\.org", url, re.I):
                    hit(found, "plain-http", path, i, line.strip(), host)
        if is_code and not path.startswith(".github/"):
            if CREDENTIALS.search(line) or BROWSER_FILES.search(line):
                hit(found, "credentials", path, i, line.strip())
            elif ext == ".py" and TOKENS.search(line) and re.search(r"environ|getenv", line):
                hit(found, "credential-token", path, i, line.strip())
        if is_code and SHELL_PIPE.search(line) and not comment:
            runs = ext in (".sh", ".bash", ".bat", ".cmd", ".ps1") or re.search(r"subprocess|os\.system|os\.popen|Popen|check_call|check_output|\brun\(", line)
            hit(found, "shell-pipe" if runs else "shell-pipe-text", path, i, line.strip())
    if is_code and ext in (".cmake",) or os.path.basename(path) == "CMakeLists.txt":
        scan_cmake(found, path, text)


def scan_cmake(found, path, text):
    clean = re.sub(r"#[^\n]*", "", text)
    for m in re.finditer(r"\b(ExternalProject_Add|FetchContent_Declare)\s*\((.*?)\)\s*$", clean, re.S | re.M | re.I):
        body = m.group(2)
        tag = re.search(r"\bGIT_TAG\s+\"?([^\s\")]+)", body)
        url = re.search(r"\bURL\s+\"?([^\s\")]+)", body)
        line = clean[:m.start()].count("\n") + 1
        if tag and not re.fullmatch(r"[0-9a-f]{40}|\$\{[^}]+\}", tag.group(1)) and not re.fullmatch(r"v?\d+(\.\d+)+\S*", tag.group(1)):
            hit(found, "cmake-download", path, line, f"{m.group(1)}(... GIT_TAG {tag.group(1)} ...)", "branch, not a commit or release")
        if url and not re.search(r"\bURL_(HASH|MD5)\b", body):
            hit(found, "cmake-download", path, line, f"{m.group(1)}(... URL {url.group(1)} ...)", "no URL_HASH")
    for m in re.finditer(r"\bfile\s*\(\s*DOWNLOAD\b(.*?)\)", clean, re.S | re.I):
        if not re.search(r"EXPECTED_(HASH|MD5)", m.group(1)):
            hit(found, "cmake-download", path, clean[:m.start()].count("\n") + 1, "file(DOWNLOAD" + m.group(1)[:200], "no EXPECTED_HASH")


# ----------------------------------------------------------------------------- Python checks

def dotted(node):
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Attribute):
        base = dotted(node.value)
        return f"{base}.{node.attr}" if base else node.attr
    if isinstance(node, ast.Call):
        return dotted(node.func)
    return ""


def names_in(node):
    out = set()
    for n in ast.walk(node):
        if isinstance(n, ast.Call):
            d = dotted(n.func)
            out.add(d.rsplit(".", 1)[-1])
            out.add(d.split(".", 1)[0])
        elif isinstance(n, ast.Subscript) and isinstance(n.slice, ast.Slice) and isinstance(n.slice.step, ast.UnaryOp):
            out.add("[::-1]")
    return out


def literal(node):
    return isinstance(node, ast.Constant) or (isinstance(node, ast.JoinedStr) and all(isinstance(v, ast.Constant) for v in node.values))


def string_parts(node):
    """Literal text of a str or f-string argument (f-string expressions become '{}')."""
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return node.value
    if isinstance(node, ast.JoinedStr):
        return "".join(v.value if isinstance(v, ast.Constant) else "{}" for v in node.values)
    return None


PIP_FUNCS = {"pip_install", "pip_install_wrapper", "installPackage", "install_package", "install_packages", "pipInstall"}
IMPORT_EFFECTS = {"pip_install": "installs packages", "pip_install_wrapper": "installs packages", "installPackage": "installs packages",
                  "install_package": "installs packages", "check_call": "runs a subprocess", "check_output": "runs a subprocess",
                  "run": None, "Popen": "runs a subprocess", "call": None, "system": "runs a shell command", "popen": "runs a shell command",
                  "urlopen": "downloads", "urlretrieve": "downloads", "rmtree": "deletes files", "remove": None, "unlink": None,
                  "AddNewNodeByClass": "adds nodes to every user's scene", "AddNode": "adds nodes to every user's scene",
                  "download": "downloads", "downloadFile": "downloads"}
IMPORT_GLOBAL = {"filterwarnings": "silences warnings for everything", "simplefilter": "silences warnings for everything",
                 "disable": None, "insert": None, "append": None, "putenv": "changes environment variables",
                 "setdefaultencoding": "changes the default encoding"}


def scan_python(found, path, text, pip_specs):
    lines = text.splitlines()
    try:
        with warnings.catch_warnings():  # the extension's own invalid escapes are not our concern
            warnings.simplefilter("ignore", SyntaxWarning)
            tree = ast.parse(text)
    except (SyntaxError, ValueError):
        return None
    in_string = {i for n in ast.walk(tree) if isinstance(n, ast.Constant) and isinstance(n.value, (str, bytes, int))
                 for i in range(n.lineno, (n.end_lineno or n.lineno) + 1)}
    long_lines = [i for i, line in enumerate(lines, 1) if len(line) > 1000 and i not in in_string and not line.lstrip().startswith("#")]
    if long_lines:
        hit(found, "minified-code", path, long_lines[0], lines[long_lines[0] - 1][:200], f"{len(long_lines)} lines over 1000 characters")
    # identifiers that mix alphabets
    try:
        for tok in tokenize.generate_tokens(io.StringIO(text).readline):
            if tok.type == tokenize.NAME and not tok.string.isascii():
                scripts = {unicodedata.name(c, "?").split(" ")[0] for c in tok.string if c.isalpha()}
                if len(scripts) > 1:
                    hit(found, "mixed-script-name", path, tok.start[0], show(lines[tok.start[0] - 1]), tok.string)
    except (tokenize.TokenError, IndentationError, SyntaxError):
        pass

    chr_lines = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            name = dotted(node.func)
            short = name.rsplit(".", 1)[-1]
            line = getattr(node, "lineno", None)
            src = lines[line - 1].strip() if line and line <= len(lines) else ""
            args = node.args + [k.value for k in node.keywords]
            if short in ("exec", "eval", "compile", "execfile") and name in (short, "builtins." + short, "__builtins__." + short) and args:
                inner = names_in(args[0])
                if inner & DECODERS or "[::-1]" in inner or "chr" in inner:
                    hit(found, "exec-decoded", path, line, src)
                elif not literal(args[0]) and short != "compile":
                    hit(found, "exec-dynamic", path, line, src)
            elif short in ("__import__", "import_module") and args and not literal(args[0]):
                inner = names_in(args[0])
                if inner & DECODERS or "[::-1]" in inner or "chr" in inner:
                    hit(found, "exec-decoded", path, line, src)
            elif name in ("marshal.loads", "marshal.load"):
                hit(found, "marshal", path, line, src)
            elif short == "getattr" and args and dotted(args[0]) in ("builtins", "__builtins__", "globals", "vars", "locals", "sys.modules") \
                    and len(args) > 1 and not literal(args[1]):
                hit(found, "computed-attribute", path, line, src)
            elif short == "join" and args and isinstance(args[0], (ast.GeneratorExp, ast.ListComp)) and "chr" in names_in(args[0]) \
                    and any(isinstance(g.iter, (ast.List, ast.Tuple)) and len(g.iter.elts) >= 6 or
                            isinstance(g.iter, ast.Constant) and isinstance(g.iter.value, bytes) for g in args[0].generators):
                hit(found, "char-codes", path, line, src)
            elif short in ("compile", "match", "search", "fullmatch", "findall", "finditer", "sub", "split") and name.startswith("re.") and args:
                pat = string_parts(args[0])
                if pat and re.search(r"\((?:[^()\\]|\\.)*[+*](?:[^()\\]|\\.)*\)[+*{]", pat):
                    hit(found, "risky-regex", path, line, src)
            if short in PIP_FUNCS and args:
                spec = string_parts(args[0])
                if spec:
                    pip_specs.append((path, line, spec))
            if short in ("check_call", "check_output", "run", "Popen", "call") and args and isinstance(args[0], (ast.List, ast.Tuple)):
                parts = [string_parts(e) for e in args[0].elts]
                if "pip" in parts and "install" in parts:
                    rest = parts[parts.index("install") + 1:]
                    pip_specs.append((path, line, " ".join(p if p is not None else "{}" for p in rest)))
        elif isinstance(node, ast.BinOp) and isinstance(node.op, ast.Add) and node.lineno not in chr_lines:
            if sum(1 for n in ast.walk(node) if isinstance(n, ast.Call) and dotted(n.func) == "chr") >= 6:
                chr_lines.add(node.lineno)
                hit(found, "char-codes", path, node.lineno, lines[node.lineno - 1].strip())
        elif isinstance(node, ast.Constant) and isinstance(node.value, str) and len(node.value) >= 300:
            s = node.value
            if re.fullmatch(r"[A-Za-z0-9+/=\s]+", s) and entropy(s) > 4.5 or re.fullmatch(r"(?:[0-9a-fA-F]{2}\s*){150,}", s):
                hit(found, "encoded-blob", path, node.lineno, s[:80] + "...", f"{len(s)} characters")
        elif isinstance(node, ast.Subscript) and isinstance(node.slice, ast.Slice) and isinstance(node.slice.step, ast.UnaryOp) \
                and isinstance(node.value, ast.Constant) and isinstance(node.value.value, (str, bytes)) and len(node.value.value) >= 12:
            hit(found, "char-codes", path, node.lineno, lines[node.lineno - 1].strip())
    return tree, lines


def entropy(s):
    s = re.sub(r"\s", "", s)
    if not s:
        return 0.0
    counts = {}
    for c in s:
        counts[c] = counts.get(c, 0) + 1
    return -sum(n / len(s) * math.log2(n / len(s)) for n in counts.values())


def scan_import_time(found, path, tree, lines):
    """Calls that run when the module is imported (module level and class bodies, not functions or __main__)."""
    def statements(body):
        for st in body:
            if isinstance(st, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)):
                continue
            if isinstance(st, ast.If) and "__name__" in ast.dump(st.test) and "__main__" in ast.dump(st.test):
                continue
            if isinstance(st, ast.ClassDef):
                yield from statements(st.body)
                continue
            yield st

    def walk(node):
        stack = [node]
        while stack:
            n = stack.pop()
            yield n
            stack.extend(c for c in ast.iter_child_nodes(n)
                         if not isinstance(c, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda, ast.ClassDef)))

    for st in statements(tree.body):
        for node in walk(st):
            if not isinstance(node, ast.Call):
                continue
            name = dotted(node.func)
            short = name.rsplit(".", 1)[-1]
            src = lines[node.lineno - 1].strip() if node.lineno <= len(lines) else ""
            what = IMPORT_EFFECTS.get(short)
            if short in ("run", "call") and name.startswith("subprocess."):
                what = "runs a subprocess"
            if short in ("remove", "unlink") and name.startswith(("os.", "pathlib")):
                what = "deletes files"
            if short in ("get", "post", "put") and name.startswith(("requests.", "httpx.")):
                what = "makes a network request"
            if what:
                hit(found, "import-side-effect", path, node.lineno, src, what)
                continue
            glob = IMPORT_GLOBAL.get(short)
            if short in ("insert", "append") and name in ("sys.path.insert", "sys.path.append"):
                glob = "changes sys.path"
            if short == "disable" and name == "logging.disable":
                glob = "silences logging for everything"
            if short in ("filterwarnings", "simplefilter") and not name.startswith("warnings."):
                glob = None
            if glob:
                hit(found, "import-global-change", path, node.lineno, src, glob)
        if isinstance(st, (ast.Assign, ast.AugAssign)):
            targets = st.targets if isinstance(st, ast.Assign) else [st.target]
            for t in targets:
                if isinstance(t, ast.Subscript) and dotted(t.value) == "os.environ":
                    hit(found, "import-global-change", path, st.lineno, lines[st.lineno - 1].strip(), "changes environment variables")


# ----------------------------------------------------------------------------- install specs

SPEC_NAME = re.compile(r"^([A-Za-z0-9][A-Za-z0-9._-]*)(\[[^\]]*\])?\s*(.*)$")


def norm(name):
    return re.sub(r"[-_.]+", "-", name).lower()


def pins_shared(name, rest):
    """An exact pin, a cap within a release series (<1.10), or numpy<2; a cap at the next major version is fine."""
    if re.search(r"==|<=|~=", rest):
        return True
    for cap in re.findall(r"<(?!=)\s*([\d.]+)", rest):
        if "." in cap.strip(".") or (name == "numpy" and cap.strip(".") in ("1", "2")):
            return True
    return False


def scan_pip(found, specs, pypi=False, torch_aware=()):
    names = {}
    for path, line, spec in specs:
        tokens = spec.split(";", 1)[0].split()  # drop environment markers
        i = 0
        while i < len(tokens):
            tok = tokens[i]
            if tok in ("--index-url", "-i", "--extra-index-url", "--trusted-host", "--find-links", "-f") or tok.startswith(
                    ("--index-url=", "--extra-index-url=", "--trusted-host=", "--find-links=")):
                target = tok.split("=", 1)[1] if "=" in tok else (tokens[i + 1] if i + 1 < len(tokens) else "")
                host = (urllib.parse.urlsplit(target if "://" in target else "//" + target).hostname or "").lower()
                if host not in TRUSTED_INDEXES:
                    hit(found, "package-index", path, line, spec, host)
                i += 1 if "=" in tok else 2
                continue
            if tok in ("-e", "--editable", "-r", "--requirement", "-c", "--constraint", "--target", "-t", "--prefix", "--root",
                       "--platform", "--python-version", "--implementation", "--abi", "--only-binary", "--no-binary",
                       "--upgrade-strategy", "--progress-bar", "--log", "--cache-dir", "--src", "--report", "--timeout",
                       "--retries", "--proxy", "--cert", "--client-cert", "--config-settings", "-C", "--global-option"):
                i += 2
                continue
            if tok.startswith("-") or tok in (",", "{}") or "{" in tok or tok.startswith((".", "/", "~")):
                i += 1
                continue
            if re.match(r"(?:git\+|https?://|file:)", tok) or tok.endswith((".whl", ".zip", ".tar.gz")):
                hit(found, "pip-url", path, line, spec)
                host = urllib.parse.urlsplit(tok.replace("git+", "")).hostname or ""
                if re.fullmatch(r"\d{1,3}(?:\.\d{1,3}){3}", host):
                    hit(found, "raw-ip", path, line, spec, host)
                i += 1
                continue
            m = SPEC_NAME.match(tok)
            if m:
                name, rest = norm(m.group(1)), m.group(3)
                if i + 1 < len(tokens) and re.match(r"^(==|<=|<|~=|!=|>=|>)", tokens[i + 1]):
                    rest += tokens[i + 1]
                if name in SHARED and pins_shared(name, rest):
                    hit(found, "pip-pin-shared", path, line, spec, name)
                if name in QT:
                    hit(found, "pip-qt", path, line, spec, name)
                if name in TORCH:
                    hit(found, "pip-torch-fallback" if path in torch_aware else "pip-torch", path, line, spec, name)
                names.setdefault(name, (path, line, spec))
            i += 1
    if len(names) > 10:
        p, l, s = next(iter(names.values()))
        hit(found, "pip-many", p, l, ", ".join(sorted(names))[:300], f"{len(names)} packages")
    if pypi:
        for name, (path, line, spec) in sorted(names.items())[:40]:
            check_pypi(found, name, path, line, spec)


_PYPI = {}


def check_pypi(found, name, path, line, spec):
    if name not in _PYPI:
        try:
            req = urllib.request.Request(f"https://pypi.org/pypi/{urllib.parse.quote(name)}/json",
                                         headers={"User-Agent": "slicer-extensions-dashboard"})
            with urllib.request.urlopen(req, timeout=30) as r:
                d = json.load(r)
            uploads = [f.get("upload_time_iso_8601") for files in d.get("releases", {}).values() for f in files if f.get("upload_time_iso_8601")]
            _PYPI[name] = {"exists": True, "first": min(uploads) if uploads else None}
        except urllib.error.HTTPError as e:
            _PYPI[name] = {"exists": False} if e.code == 404 else None
        except (urllib.error.URLError, TimeoutError, ValueError):
            _PYPI[name] = None
    info = _PYPI[name]
    if info is None:
        return
    if not info["exists"]:
        std = name.replace("-", "_") in getattr(sys, "stdlib_module_names", ())
        hit(found, "pypi-missing", path, line, spec, f"{name} (a standard-library module, which needs no install)" if std else name)
        return
    if info.get("first"):
        age = dt.datetime.now(dt.timezone.utc) - dt.datetime.fromisoformat(info["first"].replace("Z", "+00:00"))
        if age.days < 90:
            hit(found, "pypi-new", path, line, spec, f"{name}: first published {age.days} days ago")
    if name not in POPULAR:
        close = [p for p in POPULAR if p != name and not name.startswith(p) and not p.startswith(name) and len(name) >= 4
                 and (edit_distance(p, name) == 1 or (edit_distance(p, name) == 2 and len(p) == len(name) and len(name) >= 8))]
        if close:
            hit(found, "pypi-lookalike", path, line, spec, f"{name} resembles {close[0]}")


def edit_distance(a, b):
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


# ----------------------------------------------------------------------------- whole repository

BINARY_MAGIC = (b"\x7fELF", b"MZ", b"\xfe\xed\xfa\xce", b"\xfe\xed\xfa\xcf", b"\xce\xfa\xed\xfe", b"\xcf\xfa\xed\xfe", b"\xca\xfe\xba\xbe")
EXEC_EXT = {".exe", ".dll", ".so", ".dylib", ".pyd", ".bin", ".msi", ".app", ".jar", ".class"}
ARCHIVE_EXT = (".zip", ".tar", ".tar.gz", ".tgz", ".gz", ".bz2", ".xz", ".7z", ".rar", ".whl", ".egg")
PICKLE_EXT = (".pkl", ".pickle", ".pt", ".pth", ".joblib", ".ckpt", ".sav")
AGENT_FILES = re.compile(r"(^|/)(CLAUDE\.md|AGENTS\.md|GEMINI\.md|\.cursorrules|\.windsurfrules|\.clinerules|copilot-instructions\.md)$|(^|/)\.cursor/rules/", re.I)


TEXT_NAMES = {"CMakeLists.txt", "Makefile", "Dockerfile", "LICENSE", "LICENCE", "COPYING", "README", ".gitmodules"}


def text_type(rel, data):
    """Source code and documentation; not data formats such as .nrrd whose header is text."""
    name = os.path.basename(rel)
    ext = os.path.splitext(name)[1].lower()
    return ext in CODE_EXT or ext in DOC_EXT or ext in (".rst", ".cfg") or name in TEXT_NAMES or \
        name.lower().startswith("requirements") or (not ext and data[:2] == b"#!")


def scan(root, skipped=(), pypi=False):
    """All checks over the extension at root. Returns a list of hits, grouped and capped per check and file."""
    found, pip_specs = [], []
    files = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(d for d in dirnames if d not in (".git", "node_modules"))
        for fn in sorted(filenames):
            full = os.path.join(dirpath, fn)
            if not os.path.islink(full):
                files.append(os.path.relpath(full, root).replace(os.sep, "/"))
    names = files + [s["path"] for s in skipped]
    for rel in names:
        low = rel.lower()
        ext = os.path.splitext(low)[1]
        if low.endswith((".pyc", ".pyo")):
            hit(found, "bytecode", rel)
        elif ext in EXEC_EXT and ext not in (".bin",):
            hit(found, "binary-executable", rel)
        elif low.endswith(ARCHIVE_EXT):
            hit(found, "archive", rel)
        elif low.endswith(PICKLE_EXT):
            hit(found, "pickle-file", rel)
        if AGENT_FILES.search(rel):
            hit(found, "agent-instructions", rel)
        if os.path.basename(rel) == ".gitmodules":
            hit(found, "submodules", rel)
        if os.path.basename(rel) == "setup.py":
            hit(found, "setup-hooks", rel)
    parsed = {}
    for rel in files:
        full = os.path.join(root, rel)
        try:
            with open(full, "rb") as f:
                data = f.read(2_000_001)
        except OSError:
            continue
        if data[:4] in BINARY_MAGIC or data[:2] == b"MZ" and b"PE\0\0" in data[:1024]:
            if not any(h["id"] == "binary-executable" and h["file"] == rel for h in found):
                hit(found, "binary-executable", rel, detail="executable file header")
            continue
        if b"\0" in data[:8192] or len(data) > 2_000_000 or not text_type(rel, data):
            continue
        text = data.decode("utf-8", "replace")
        scan_text(found, rel, text)
        if rel.endswith((".py", ".pyw")):
            result = scan_python(found, rel, text, pip_specs)
            if result:
                parsed[rel] = result
        elif re.search(r"(^|/)requirements[^/]*\.txt$", rel) and not re.search(r"dev|test|doc|lint|ci\b|build", os.path.basename(rel), re.I):
            for i, line in enumerate(text.splitlines(), 1):
                line = line.split("#", 1)[0].strip()
                if line:
                    pip_specs.append((rel, i, line))
    for rel in startup_files(root, files, parsed):
        tree, lines = parsed[rel]
        scan_import_time(found, rel, tree, lines)
    torch_aware = {rel for rel, (_, lines) in parsed.items() if any("PyTorchUtils" in line for line in lines)}
    scan_pip(found, pip_specs, pypi=pypi, torch_aware=torch_aware)
    return group(found)


def startup_files(root, files, parsed):
    """Python files Slicer runs at startup: each scripted module's main file and what it imports at module level.

    Without any recognizable scripted module, every non-test file counts (the safe assumption)."""
    mains = []
    for rel in files:
        if os.path.basename(rel) != "CMakeLists.txt":
            continue
        try:
            with open(os.path.join(root, rel), encoding="utf-8", errors="replace") as f:
                cm = re.sub(r"#[^\n]*", "", f.read())
        except OSError:
            continue
        for m in re.finditer(r"slicerMacroBuildScripted(?:Module|CLI)\s*\((.*?)\)", cm, re.S):
            name = re.search(r"\bNAME\s+\"?([\w.${}-]+)", m.group(1))
            d = os.path.dirname(rel)
            mod = name.group(1) if name and "$" not in name.group(1) else os.path.basename(d)
            cand = f"{d}/{mod}.py" if d else f"{mod}.py"
            if cand in parsed:
                mains.append(cand)
            else:  # NAME through a variable: the .py files listed next to the CMakeLists.txt
                mains += [p for p in parsed if os.path.dirname(p) == d and not TEST_DIRS.search(p)][:3]
    if not mains:
        return [p for p in parsed if not TEST_DIRS.search(p) and os.path.basename(p) != "setup.py"]
    by_module = {}
    for p in parsed:
        stem = p[:-3]
        by_module.setdefault(os.path.basename(stem[:-9] if stem.endswith("/__init__") else stem), []).append(p)
    seen, todo = set(), list(dict.fromkeys(mains))
    while todo:
        p = todo.pop()
        if p in seen:
            continue
        seen.add(p)
        tree, _ = parsed[p]
        for st in tree.body:
            names = []
            if isinstance(st, ast.Import):
                names = [a.name for a in st.names]
            elif isinstance(st, ast.ImportFrom):
                names = ([st.module] if st.module else []) + [a.name for a in st.names]
            elif isinstance(st, ast.Try):
                for s2 in st.body:
                    if isinstance(s2, ast.Import):
                        names += [a.name for a in s2.names]
                    elif isinstance(s2, ast.ImportFrom):
                        names += ([s2.module] if s2.module else []) + [a.name for a in s2.names]
            for n in names:
                for part in n.split("."):
                    for cand in by_module.get(part, []):
                        if cand not in seen and not TEST_DIRS.search(cand):
                            todo.append(cand)
    return sorted(seen)


def group(found, per_file=3):
    """At most a few hits per check and file, with the count of the rest."""
    out, seen = [], {}
    for h in found:
        k = (h["id"], h["file"])
        seen[k] = seen.get(k, 0) + 1
        if seen[k] <= per_file:
            out.append(h)
    first = set()
    for h in out:
        k = (h["id"], h["file"])
        if seen[k] > per_file and k not in first:
            h["more"] = seen[k] - per_file
        first.add(k)
        level, category, title, _, _ = CHECKS[h["id"]]
        h.update(level=level, category=category, title=title)
    order = {DEFECT: 0, CHECK: 1, NOTE: 2}
    return sorted(out, key=lambda h: (order[h["level"]], h["id"], h["file"], h["line"] or 0))


def doc():
    lines = ["# Automatic checks", "",
             "These checks run on every extension submitted to the dashboard, without AI. A **defect** is something the "
             "submitter fixes before the extension is merged, whatever the AI reviewers conclude. A **check** is shown to "
             "maintainers, who decide in context. Nothing in the extension is run; files are read as text.", ""]
    for level, heading in ((DEFECT, "Defects (fix before merge)"), (CHECK, "Checks (a maintainer looks)"), (NOTE, "Notes")):
        lines += [f"## {heading}", ""]
        for cid, (lv, cat, title, why, fix) in CHECKS.items():
            if lv == level:
                lines += [f"### {title} (`{cid}`)", "", why, "", f"**Fix:** {fix}", ""]
    return "\n".join(lines)


if __name__ == "__main__":
    if "--doc" in sys.argv:
        print(doc())
    else:
        print(json.dumps(scan(sys.argv[1], pypi="--pypi" in sys.argv), indent=1, ensure_ascii=False))
