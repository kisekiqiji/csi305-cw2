# YR Xu CW2 CPU run

This run used the course benchmark and the supplied AASIST, Spectra-AASIST and Spectra-0 weights. The clean baseline contains 500 files per model. Track A evaluates the same 250 bonafide files per model and condition, paired to each file's clean prediction. The spoof decision threshold is 0.5 throughout.

| Condition | Setting |
|---|---|
| Noise | SNR 20 dB |
| Reverberation | RT60 0.25 s |
| MP3 | 32 kb/s |

The random seed was 307. The run used Python 3.11.18, ONNX Runtime 1.22.1 with the CPU execution provider, and FFmpeg 7.1.1.

- [Baseline metrics](baseline_metrics.csv) contains three rows from the official baseline summary.
- [Track A paired summary](track_a_paired_summary.csv) contains nine rows from the official paired summary. Rates are fractions. Score shift is transformed score minus clean score.

To reproduce using the module's course toolkit, run the clean baseline with all three models on CPU. Run the supplied `transform_audio.py` with its default Track A settings, then evaluate `data/transformed/track_a` with the same three models on CPU and `BASELINE_RESULTS = "results/baseline"`. Use a fresh result directory for the transformed run.
