> *This review was done by AI models (Claude Opus 5.5, GPT-6.2 Astra, Gemini 4 Neon, Claude Sonnet 5.5, code only) through the Slicer extensions dashboard, and checked by the maintainer posting it. The extension source was read, not executed. Full review: https://pieper.github.io/extensions-dashboard/review.html?ext=ImpactSeg&dir=67145e42cad6-deep*

Thanks for ImpactSeg!

Suggestions for a later update:

- [`ImpactSeg/ImpactSeg.py:18`](https://github.com/vboussot/SlicerImpactSeg/blob/67145e42cad645e40e98cbac18a78ae5629215fc/ImpactSeg/ImpactSeg.py#L18): If an incompatible installed KonfAI lacks any of these names, Slicer cannot import ImpactSeg. The actionable update message in setup() at lines 102–109 will never be shown in that case. Import KonfAI in setup(), check its API version first, then resolve the widget classes and reload helper.
- [`ImpactSeg/CMakeLists.txt:24-26`](https://github.com/vboussot/SlicerImpactSeg/blob/67145e42cad645e40e98cbac18a78ae5629215fc/ImpactSeg/CMakeLists.txt#L24-L26): ImpactSeg.py defines only ImpactSeg and ImpactSegWidget. Registering it as a unittest therefore does not test that the three apps are passed to KonfAI or that incompatible API versions are handled, regardless of whether the test runner reports an empty suite as success. Add an ImpactSegTest with a mocked KonfAI registration or compatibility test; keep the generic module-load tests separate.
