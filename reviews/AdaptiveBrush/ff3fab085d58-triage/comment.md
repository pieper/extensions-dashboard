> *This review was done by AI models (Claude Haiku 5.5, Gemini 3.5 Flash-Lite, DeepSeek V4.1 Flash) through the Slicer extensions dashboard, and checked by the maintainer posting it. The extension source was read, not executed. Full review: https://pieper.github.io/extensions-dashboard/review.html?ext=AdaptiveBrush&dir=ff3fab085d58-triage*

Thanks for AdaptiveBrush!

Suggestions for a later update:

- [`SegmentEditorAdaptiveBrushTester/SegmentEditorAdaptiveBrushTesterLib/GoldStandardManager.py:30-32`](https://github.com/benzwick/SlicerAdaptiveBrush/blob/ff3fab085d58e5e824345f3f922121f8775df906/SegmentEditorAdaptiveBrushTester/SegmentEditorAdaptiveBrushTesterLib/GoldStandardManager.py#L30-L32): GoldStandardManager inserts a sibling Reviewer folder into sys.path at module import, so the Tester library's import behavior depends on global interpreter state and could shadow modules with the same names. Use relative or package-qualified imports, or insert the path only inside the function that needs it.
- [`CMakeLists.txt:13`](https://github.com/benzwick/SlicerAdaptiveBrush/blob/ff3fab085d58e5e824345f3f922121f8775df906/CMakeLists.txt#L13): EXTENSION_DEPENDS is "NA" although the Tester uses optuna and the effect uses scikit-learn and scikit-image (installed on demand). The catalog entry pins scm_revision to "main", so the built artifact can change without review. Document the on-demand Python packages in the README. Pin scm_revision to a reviewed commit in the catalog entry.
