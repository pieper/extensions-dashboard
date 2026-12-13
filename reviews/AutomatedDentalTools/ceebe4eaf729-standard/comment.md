> *This review was done by AI models (Claude Haiku 5.5, Gemini 3.5 Flash-Lite, DeepSeek V4.1 Flash, Claude Haiku 5.5, code only) through the Slicer extensions dashboard, and checked by the maintainer posting it. The extension source was read, not executed. Full review: https://pieper.github.io/extensions-dashboard/review.html?ext=AutomatedDentalTools&dir=ceebe4eaf729-standard*

Thanks for AutomatedDentalTools!

Automatic checks found these problems, which need fixing before the extension can be merged ([what the checks mean](https://github.com/pieper/extensions-dashboard/blob/main/review/CHECKS.md)):

- [`VFACE/VFACE_utils/functionaq3dc.py:66`](https://github.com/DCBIA-OrthoLab/SlicerAutomatedDentalTools/blob/ceebe4eaf7294428e2670edff84b9c18a4ee17d9/VFACE/VFACE_utils/functionaq3dc.py#L66): Does something when Slicer imports the module (installs packages). Move the call into a function that runs when the user opens or uses the module.
- [`CNE/CNE.py:62`](https://github.com/DCBIA-OrthoLab/SlicerAutomatedDentalTools/blob/ceebe4eaf7294428e2670edff84b9c18a4ee17d9/CNE/CNE.py#L62): Installs packages from a non-default package index (abetlen.github.io). Install from PyPI, or document why another index is needed.
- [`SurgMovPred/SurgMovPred.py:65`](https://github.com/DCBIA-OrthoLab/SlicerAutomatedDentalTools/blob/ceebe4eaf7294428e2670edff84b9c18a4ee17d9/SurgMovPred/SurgMovPred.py#L65): Installs packages from a non-default package index (abetlen.github.io). Install from PyPI, or document why another index is needed.
- [`AREG/AREG.py:1676`](https://github.com/DCBIA-OrthoLab/SlicerAutomatedDentalTools/blob/ceebe4eaf7294428e2670edff84b9c18a4ee17d9/AREG/AREG.py#L1676): Pins or caps a package that Slicer ships (numpy). Allow the version Slicer ships, or require a minimum version only.
- [`SurgMovPred/SurgMovPred.py:171`](https://github.com/DCBIA-OrthoLab/SlicerAutomatedDentalTools/blob/ceebe4eaf7294428e2670edff84b9c18a4ee17d9/SurgMovPred/SurgMovPred.py#L171): Pins or caps a package that Slicer ships (numpy). Allow the version Slicer ships, or require a minimum version only.
