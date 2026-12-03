# CSI305 CW2 — Audio Deepfake Detector Robustness Analysis

Analysis toolkit and aggregated results from a coursework study on the robustness of three
audio anti-spoofing detectors under common audio post-processing (noise, MP3 compression,
reverberation, bandwidth limitation).

Given the per-file prediction tables produced by the course inference toolkit, these two
scripts regenerate every summary table and figure used in the report:

| Script | Input | Output |
|---|---|---|
| `analysis/baseline_report.py` | `results/baseline/predictions.csv` | metric table, per-codec FPR, per-attack FNR, error overlap, score histograms |
| `analysis/transformed_report.py` | `results/transformed/paired_summary.csv` | per-track paired tables (clean vs transformed), FPR/FNR figures |

## Detectors and data

Three detectors are compared: **AASIST**, **Spectra-AASIST** and **Spectra-0**, evaluated on a
500-file subset (250 bonafide / 250 spoof) of the **ASVspoof 5** evaluation set. Scores are
`P(spoof)` with a fixed 0.5 decision threshold on every run.

Transformation conditions (four types, two strengths each, each generated independently from
the clean source):

| Type | Parameters |
|---|---|
| additive noise | SNR 20 dB, 5 dB |
| MP3 compression | 32 kb/s, 16 kb/s |
| synthetic reverberation | RT60 0.3 s, 0.9 s |
| low-pass filtering | 3400 Hz, 2000 Hz |

## What is included

- `analysis/*.py` — the two report scripts (no external dependencies beyond numpy, pandas, matplotlib)
- `analysis/out/` — aggregated tables (CSV/Markdown) and figures (PNG) produced by those scripts
- `docs/experiment-log.md` — environment versions, model checksums, condition parameters, reproduction steps

## What is deliberately **not** included

| Excluded | Why |
|---|---|
| Course toolkit (`tools/`, `run_inference.py`, `transform_audio.py`, `check_environment.py`, course README) | Written and distributed by the module; not ours to redistribute |
| Benchmark audio (`data/benchmark`, `data/transformed`) | ASVspoof 5 subset — redistribution is restricted by the dataset's own terms |
| Model weights (`model/*.onnx`, ~2.4 GB) | Upstream licences (AASIST MIT; Spectra repositories mixed MIT/Apache-2.0) |
| Per-file prediction CSVs | Contain utterance/speaker identifiers tied to the restricted dataset |

The scripts therefore expect to be dropped into a copy of the course package that already has
`data/`, `model/` and `results/` populated.

## Reproducing

```bash
# 1) Obtain the course package (tools, data, model weights) from the module.
# 2) Copy analysis/ into the package root, then:
python analysis/baseline_report.py     # writes tables + figures into analysis/out/
python analysis/transformed_report.py
```

Both scripts take optional positional arguments `[results_dir] [output_dir]`.

## Results in brief

On clean audio the two Spectra models reach 0.84–0.86 accuracy (FPR 0.22–0.26, EER 0.16–0.17),
while AASIST labels 89% of genuine speech as spoof (EER 0.36). Under transformation the two
directions separate: noise and low-bitrate MP3 push genuine speech towards "fake"
(false-positive rate 0.22 → 0.89 for Spectra-AASIST at SNR 5 dB), whereas reverberation pushes
synthetic speech towards "real" (false-negative rate 0.05 → 0.39 at RT60 0.9 s). Bandwidth
limitation barely moves either error rate, and AASIST saturates at FPR ≈ 1.0 under every
condition, so its apparent FNR improvement is an artefact of predicting "spoof" almost always.

## References

- J. Jung et al., "AASIST: Audio anti-spoofing using integrated spectro-temporal graph attention networks," ICASSP 2022.
- Lab260, Spectra-AASIST / Spectra-0 model cards (Hugging Face).
- ASVspoof 5 evaluation set, https://www.asvspoof.org/.

## License

MIT for the code and generated tables in this repository — see `LICENSE`. The underlying
dataset and model weights keep their own licences and are not redistributed here.
