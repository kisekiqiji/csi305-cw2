# Experiment log — CSI305 CW2 (Robustness of audio deepfake detectors)

Generated during the run on 2026-11-03. Every number in the report should come from the
CSV files listed here, not from hand-copied console output.

## 1. Environment

| Item | Value |
|---|---|
| Conda env | `csi305-cw2-gpu` at `<conda-env>` |
| Python | 3.11.18 |
| numpy / scipy / soundfile | 2.3.2 / 1.16.1 / 0.13.1 |
| onnxruntime-gpu | 1.22.0 (`CUDAExecutionProvider`, TensorRT EP not used) |
| cuDNN | `nvidia-cudnn-cu12==9.8.0.87` (9.27 breaks ORT 1.22 with `CUDNN_BACKEND_API_FAILED`) |
| ffmpeg | 7.1.1 (conda-forge) |
| GPU | NVIDIA GeForce RTX 4060 Laptop, 8 GB, driver 566.26 |
| DEVICE | `"gpu"` for every run |

Model weights (verified against `model/SHA256SUMS.txt`):

| Model | SHA-256 |
|---|---|
| aasist.onnx | `130e536266b7c537f9a13029e1612a9f392fd1cc827783683b6d1c062a3db5e1` |
| spectra-aasist.onnx | `85b217c72cf2ff1fc820827fa65e3dc49891fba49746931b06f1a5ad8a336a9b` |
| spectra-0.onnx | `f6924cfc536bdd87209431110072973a7ae0f4b8d3107cedd53a5f7d0439980f` |

Decision rule for every experiment: `P(spoof) = softmax(logit_spoof, logit_bonafide)[0]`,
threshold **0.5** fixed, spoof = positive class (`tools/models.py`, `SCORE_POLICY = softmax_spoof`).

## 2. Data

`data/benchmark` — 500 files, 250 bonafide + 250 spoof (ASVspoof 5 evaluation subset),
selection recorded in `sampling.json` / `manifest.csv` (balanced by codec C01–C11 for
bonafide, attack A17–A32 for spoof, 125F/125M in each class).

## 3. Part 1 — clean baseline

```text
DATASET_FOLDER = "data/benchmark"   RESULT_FOLDER = "results/baseline"
MODELS = ["aasist", "spectra_aasist", "spectra_0"]   DEVICE = "gpu"
```

Outputs: `results/baseline/{predictions.csv, metrics.csv, <model>_predictions.csv/.json}`

| Detector | TP | TN | FP | FN | Accuracy | FPR | FNR | Spoof det. rate | EER |
|---|---|---|---|---|---|---|---|---|---|
| AASIST | 238 | 27 | 223 | 12 | 0.530 | 0.892 | 0.048 | 0.952 | 0.360 |
| Spectra-AASIST | 237 | 194 | 56 | 13 | 0.862 | 0.224 | 0.052 | 0.948 | 0.164 |
| Spectra-0 | 234 | 185 | 65 | 16 | 0.838 | 0.260 | 0.064 | 0.936 | 0.172 |

Breakdowns: `analysis/out/baseline_fpr_by_codec.csv`, `baseline_fnr_by_attack.csv`,
`baseline_error_by_gender.csv`, `baseline_error_overlap.csv`.

## 4. Part 2 — transformation attack

Both classes transformed so the same conditions serve Track A (bonafide, FPR) and
Track B (spoof, FNR); each condition is generated independently from the clean source.

```text
TRACK = "both"   RANDOM_SEED = 307   OUTPUT_FOLDER = "data/transformed/both"
DATASET_FOLDER = "data/transformed/both"   RESULT_FOLDER = "results/transformed"
BASELINE_RESULTS = "results/baseline"
```

| # | type | parameters | condition folder |
|---|---|---|---|
| 1 | noise | `snr_db = 20` | `noise_snr20_seed307` |
| 2 | noise | `snr_db = 5` | `noise_snr5_seed307` |
| 3 | mp3 | `bitrate = 32` kb/s | `mp3_bitrate32` |
| 4 | mp3 | `bitrate = 16` kb/s | `mp3_bitrate16` |
| 5 | reverb | `rt60 = 0.3` s | `reverb_rt600.3_seed307` |
| 6 | reverb | `rt60 = 0.9` s | `reverb_rt600.9_seed307` |
| 7 | lowpass | `cutoff = 3400` Hz | `lowpass_cutoff3400` |
| 8 | lowpass | `cutoff = 2000` Hz | `lowpass_cutoff2000` |

8 conditions × 500 files = 4000 generated WAVs (16 kHz mono float32), 12000 detections
(3 detectors × 4000). Per-file transformation parameters, seeds, source and output
checksums are in `data/transformed/both/manifest.csv` and each `condition.json`.

Outputs: `results/transformed/{predictions.csv, metrics.csv, paired_predictions.csv, paired_summary.csv}`

Headline paired numbers (clean → transformed, same 250 files; full table in
`analysis/out/attacked_paired_tables.md`):

| Track | Detector | Condition | clean → transformed | mean score shift |
|---|---|---|---|---|
| A (FPR) | Spectra-AASIST | noise 5 dB | 0.224 → 0.888 | +0.610 |
| A (FPR) | Spectra-AASIST | mp3 16 kb/s | 0.224 → 0.820 | +0.575 |
| A (FPR) | Spectra-0 | mp3 16 kb/s | 0.260 → 0.640 | +0.386 |
| A (FPR) | Spectra-0 | noise 5 dB | 0.260 → 0.636 | +0.353 |
| B (FNR) | Spectra-AASIST | reverb RT60 0.9 s | 0.052 → 0.392 | −0.349 |
| B (FNR) | Spectra-0 | reverb RT60 0.9 s | 0.064 → 0.388 | −0.339 |
| B (FNR) | Spectra-AASIST | reverb RT60 0.3 s | 0.052 → 0.248 | −0.202 |
| B (FNR) | AASIST | any condition | 0.048 → ≤0.036 | +0.03…+0.04 |

## 5. Reproduce

```powershell
$env:Path = "<conda-env>;<conda-env>\Library\bin;" + $env:Path
cd <course-package>

python check_environment.py        # dependency, dataset and model checksums
python run_inference.py            # settings at the top of the file (baseline or transformed)
python transform_audio.py          # generates the 8 conditions above
python analysis\baseline_report.py # Part 1 tables + figures -> analysis\out
python analysis\transformed_report.py  # Part 2 tables + figures -> analysis\out
```

`results/*_predictions.json` stores dataset/model/code hashes and run settings; resume is
refused when anything differs, so an interrupted run must target a fresh result folder.

## 6. Known environment gotchas (for the appendix)

1. `environment-gpu.yml` pins `onnxruntime-gpu[cuda,cudnn]==1.22.1`, which does not exist on
   PyPI (GPU builds stop at 1.22.0). A corrected copy is created at
   `<conda-env>/environment-gpu-fixed.yml`.
2. The extra pulls the newest cuDNN (9.27), whose frontend is incompatible with ORT 1.22.0
   (`CUDNN_BACKEND_API_FAILED` on the first Conv). Pinning `nvidia-cudnn-cu12==9.8.0.87` fixes it.
3. Both Spectra weights were downloaded from the course box share
   (`<internal course share>`) because hf-mirror 302-redirects them to
   `cas-bridge.xethub.hf.co`, which is unreachable from campus; sizes and SHA-256 were
   verified against `SHA256SUMS.txt`.
