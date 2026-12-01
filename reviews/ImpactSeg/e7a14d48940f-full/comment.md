> *This review was done by AI models (Claude Sonnet 5.5, GPT-6.1 Terra, Gemini 4 Argon) through the Slicer extensions dashboard, and checked by the maintainer posting it. The extension source was read, not executed. Full review: https://pieper.github.io/extensions-dashboard/review.html?ext=ImpactSeg&dir=e7a14d48940f-full*

Thanks for ImpactSeg!

Suggestions for a later update:

- [`ImpactSeg/ImpactSeg.py:18`](https://github.com/vboussot/SlicerImpactSeg/blob/e7a14d48940fdff83adce2763d9c0951498b74a9/ImpactSeg/ImpactSeg.py#L18): `ImpactSeg.py` imports `KonfAIAppTemplateWidget`, `KonfAICoreWidget`, and `_is_reload_setup` at the top level of the module (line 18) before `setup()` checks `KONFAI_SLICER_API_VERSION` (lines 102-109). If a future or older version of the `KonfAI` extension removes or renames any of those symbols, importing `ImpactSeg` at Slicer startup will fail with an `ImportError`, bypassing the user-friendly `slicer.util.errorDisplay` version check in `setup()`. Additionally, if Slicer loads `ImpactSeg.py` before `KonfAI.py` is on `sys.path` or if `KonfAI` is missing, the module fails at import time. Move `from KonfAI import KonfAIAppTemplateWidget, KonfAICoreWidget, _is_reload_setup` inside `ImpactSegWidget.setup()` after the `KONFAI_SLICER_API_VERSION` check.
