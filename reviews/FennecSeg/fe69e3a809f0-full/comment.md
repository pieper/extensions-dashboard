> *This review was done by AI models (Claude Sonnet 5.5, GPT-6.1 Terra, Gemini 4 Argon) through the Slicer extensions dashboard, and checked by the maintainer posting it. The extension source was read, not executed. Full review: https://pieper.github.io/extensions-dashboard/review.html?ext=FennecSeg&dir=fe69e3a809f0-full*

Thanks for FennecSeg!

Suggestions for a later update:

- [`FennecSeg/Resources/Scripts/fennecseg_runner.py:70-74`](https://github.com/pycadd/SlicerFennecSeg/blob/fe69e3a809f01c0aac97893a05777374eec58546/FennecSeg/Resources/Scripts/fennecseg_runner.py#L70-L74): Pressing Segment starts loading each uncached selected model without a confirmation dialog. README.md states that each model is about 72 MB, so selecting multiple models can initiate several large downloads even if PyTorch was already installed and its confirmation is never shown. Before starting uncached model downloads, show the selected models, approximate total download size and destination, and allow the user to cancel.
- [`FennecSeg/FennecSeg.py:330-337`](https://github.com/pycadd/SlicerFennecSeg/blob/fe69e3a809f01c0aac97893a05777374eec58546/FennecSeg/FennecSeg.py#L330-L337): The GUI callback blocks while waiting for the next stdout line or process termination. During a quiet model download or CPU inference, event processing cannot occur until output arrives, making Slicer unresponsive despite inference running in a subprocess. Consume subprocess output asynchronously using Qt process signals or a worker and keep the GUI event loop running.
