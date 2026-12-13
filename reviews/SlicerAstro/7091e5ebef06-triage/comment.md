> *This review was done by AI models (Claude Haiku 5.5, Gemini 3.5 Flash-Lite, DeepSeek V4.1 Flash) through the Slicer extensions dashboard, and checked by the maintainer posting it. The extension source was read, not executed. Full review: https://pieper.github.io/extensions-dashboard/review.html?ext=SlicerAstro&dir=7091e5ebef06-triage*

Thanks for SlicerAstro!

Suggestions for a later update:

- [`CMakeLists.txt:247-252`](https://github.com/Punzo/SlicerAstro/blob/7091e5ebef063f22ec986698eff441f9524d6ca4/CMakeLists.txt#L247-L252): These third-party runtime libraries are installed with the extension. FFTW is GPL and WCSLIB is LGPL/GPL, while the extension is BSD-3 (LICENSE). The distribution terms for these bundled libraries are not stated in the repository. Add a third-party notices file listing each bundled library, its license, and the source revision. Confirm that the GPL-licensed components are compatible with how they are distributed.
- [`AstroWorkbench/CMakeLists.txt:30-38`](https://github.com/Punzo/SlicerAstro/blob/7091e5ebef063f22ec986698eff441f9524d6ca4/AstroWorkbench/CMakeLists.txt#L30-L38): A 7 MB Ogg Vorbis music file used by the VR workbench and a 3 MB FITS test cube are stored in the repository and installed with the extension, inflating every clone and every extension package. They are not executable payloads, so this is a packaging/size issue rather than a safety one. Download the music and the large test cube on demand (as the sample data already are, with SHA256 checksums) instead of committing them.
