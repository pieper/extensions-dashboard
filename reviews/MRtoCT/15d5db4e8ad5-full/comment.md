> *This review was done by AI models (Claude Sonnet 5.5, GPT-6.1 Terra, Gemini 4 Argon) through the Slicer extensions dashboard, and checked by the maintainer posting it. The extension source was read, not executed. Full review: https://pieper.github.io/extensions-dashboard/review.html?ext=MRtoCT&dir=15d5db4e8ad5-full*

Thanks for MRtoCT!

Please fix these, or tell us why they are fine, before we merge:

- [`MRtoCT/MRtoCT.py:227-228`](https://github.com/kgiraldo09/SlicerMRtoCT/blob/15d5db4e8ad533a82015c0178e4cd8d78600fdf7/MRtoCT/MRtoCT.py#L227-L228): downloadWeights raises 'WEIGHTS_URL is not set' whenever the URL contains 'kgiraldo09'. The real URL is on github.com/kgiraldo09/…, so the check always fires. A user who installs from the catalog and does not supply custom weights or a local file gets an error every time. The advertised workflow therefore does not work. It also means the download and checksum path was never exercised. Remove the placeholder check, or compare against an explicit empty or placeholder constant. Confirm that the release asset exists and matches WEIGHTS_SHA256.

Smaller suggestions (fine to do later):

- [`MRtoCT/MRtoCT.py:289-294`](https://github.com/kgiraldo09/SlicerMRtoCT/blob/15d5db4e8ad533a82015c0178e4cd8d78600fdf7/MRtoCT/MRtoCT.py#L289-L294): Both selectors accept scalar volume nodes and there is no check that the output differs from the input. If a user inadvertently selects the MR as the output, a successful generation replaces its voxel data with synthetic CT; subsequently saving that node can lose the original MR data. Reject identical input and output nodes, or require a clear explicit overwrite confirmation; consider protecting other existing output volumes as well.
- [`MRtoCT/MRtoCT.py:146-159`](https://github.com/kgiraldo09/SlicerMRtoCT/blob/15d5db4e8ad533a82015c0178e4cd8d78600fdf7/MRtoCT/MRtoCT.py#L146-L159): outputSelector accepts any scalar volume, including the input MR. updateVolumeFromArray would then replace the MR with the sCT. Inference with 0.8 overlap on 128^3 windows blocks the UI, and progress is only a 'Running...' label. The download via urlretrieve has no timeout. Reject output == input. Consider progress reporting or a background thread, and add a network timeout.
