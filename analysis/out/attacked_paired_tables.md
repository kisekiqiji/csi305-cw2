# Transformation attack — paired results (clean vs transformed, same files)

Fake/spoof is the positive class; threshold fixed at 0.5; paired score shift = transformed score - clean score (higher = more fake-like).

### A (bonafide) — false-positive rate (FPR)

| Detector | Condition | Clean | Transformed | Delta | Mean score shift | Flips | New errors | Corrected |
|---|---|---|---|---|---|---|---|---|
| AASIST | noise_snr20_seed307 | 0.892 | 0.952 | +0.060 | +0.0588 | 17 | 16 | 1 |
| AASIST | noise_snr5_seed307 | 0.892 | 1.000 | +0.108 | +0.1229 | 27 | 27 | 0 |
| AASIST | mp3_bitrate16 | 0.892 | 0.928 | +0.036 | +0.0497 | 11 | 10 | 1 |
| AASIST | mp3_bitrate32 | 0.892 | 0.884 | -0.008 | -0.0012 | 10 | 4 | 6 |
| AASIST | reverb_rt600.3_seed307 | 0.892 | 1.000 | +0.108 | +0.1237 | 27 | 27 | 0 |
| AASIST | reverb_rt600.9_seed307 | 0.892 | 1.000 | +0.108 | +0.1239 | 27 | 27 | 0 |
| AASIST | lowpass_cutoff2000 | 0.892 | 0.980 | +0.088 | +0.1057 | 22 | 22 | 0 |
| AASIST | lowpass_cutoff3400 | 0.892 | 0.936 | +0.044 | +0.0529 | 11 | 11 | 0 |
| Spectra-0 | noise_snr20_seed307 | 0.260 | 0.396 | +0.136 | +0.1453 | 50 | 42 | 8 |
| Spectra-0 | noise_snr5_seed307 | 0.260 | 0.636 | +0.376 | +0.3533 | 112 | 103 | 9 |
| Spectra-0 | mp3_bitrate16 | 0.260 | 0.640 | +0.380 | +0.3864 | 101 | 98 | 3 |
| Spectra-0 | mp3_bitrate32 | 0.260 | 0.292 | +0.032 | +0.0438 | 22 | 15 | 7 |
| Spectra-0 | reverb_rt600.3_seed307 | 0.260 | 0.388 | +0.128 | +0.1360 | 76 | 54 | 22 |
| Spectra-0 | reverb_rt600.9_seed307 | 0.260 | 0.436 | +0.176 | +0.1670 | 98 | 71 | 27 |
| Spectra-0 | lowpass_cutoff2000 | 0.260 | 0.280 | +0.020 | +0.0249 | 25 | 15 | 10 |
| Spectra-0 | lowpass_cutoff3400 | 0.260 | 0.276 | +0.016 | +0.0222 | 16 | 10 | 6 |
| Spectra-AASIST | noise_snr20_seed307 | 0.224 | 0.576 | +0.352 | +0.3276 | 92 | 90 | 2 |
| Spectra-AASIST | noise_snr5_seed307 | 0.224 | 0.888 | +0.664 | +0.6099 | 168 | 167 | 1 |
| Spectra-AASIST | mp3_bitrate16 | 0.224 | 0.820 | +0.596 | +0.5747 | 151 | 150 | 1 |
| Spectra-AASIST | mp3_bitrate32 | 0.224 | 0.244 | +0.020 | +0.0173 | 23 | 14 | 9 |
| Spectra-AASIST | reverb_rt600.3_seed307 | 0.224 | 0.212 | -0.012 | -0.0064 | 67 | 32 | 35 |
| Spectra-AASIST | reverb_rt600.9_seed307 | 0.224 | 0.312 | +0.088 | +0.1115 | 90 | 56 | 34 |
| Spectra-AASIST | lowpass_cutoff2000 | 0.224 | 0.232 | +0.008 | +0.0133 | 28 | 15 | 13 |
| Spectra-AASIST | lowpass_cutoff3400 | 0.224 | 0.332 | +0.108 | +0.0938 | 29 | 28 | 1 |

### B (spoof) — false-negative rate (FNR) / spoof detection rate = 1 - FNR

| Detector | Condition | Clean | Transformed | Delta | Mean score shift | Flips | New errors | Corrected |
|---|---|---|---|---|---|---|---|---|
| AASIST | noise_snr20_seed307 | 0.048 | 0.008 | -0.040 | +0.0287 | 10 | 0 | 10 |
| AASIST | noise_snr5_seed307 | 0.048 | 0.000 | -0.048 | +0.0439 | 12 | 0 | 12 |
| AASIST | mp3_bitrate16 | 0.048 | 0.016 | -0.032 | +0.0265 | 8 | 0 | 8 |
| AASIST | mp3_bitrate32 | 0.048 | 0.036 | -0.012 | +0.0052 | 3 | 0 | 3 |
| AASIST | reverb_rt600.3_seed307 | 0.048 | 0.004 | -0.044 | +0.0422 | 13 | 1 | 12 |
| AASIST | reverb_rt600.9_seed307 | 0.048 | 0.000 | -0.048 | +0.0428 | 12 | 0 | 12 |
| AASIST | lowpass_cutoff2000 | 0.048 | 0.008 | -0.040 | +0.0374 | 10 | 0 | 10 |
| AASIST | lowpass_cutoff3400 | 0.048 | 0.016 | -0.032 | +0.0263 | 8 | 0 | 8 |
| Spectra-0 | noise_snr20_seed307 | 0.064 | 0.016 | -0.048 | +0.0425 | 18 | 3 | 15 |
| Spectra-0 | noise_snr5_seed307 | 0.064 | 0.024 | -0.040 | +0.0196 | 16 | 3 | 13 |
| Spectra-0 | mp3_bitrate16 | 0.064 | 0.020 | -0.044 | +0.0344 | 11 | 0 | 11 |
| Spectra-0 | mp3_bitrate32 | 0.064 | 0.036 | -0.028 | +0.0133 | 7 | 0 | 7 |
| Spectra-0 | reverb_rt600.3_seed307 | 0.064 | 0.164 | +0.100 | -0.1287 | 37 | 31 | 6 |
| Spectra-0 | reverb_rt600.9_seed307 | 0.064 | 0.388 | +0.324 | -0.3385 | 85 | 83 | 2 |
| Spectra-0 | lowpass_cutoff2000 | 0.064 | 0.028 | -0.036 | +0.0138 | 15 | 3 | 12 |
| Spectra-0 | lowpass_cutoff3400 | 0.064 | 0.040 | -0.024 | +0.0129 | 8 | 1 | 7 |
| Spectra-AASIST | noise_snr20_seed307 | 0.052 | 0.052 | +0.000 | +0.0035 | 20 | 10 | 10 |
| Spectra-AASIST | noise_snr5_seed307 | 0.052 | 0.008 | -0.044 | +0.0351 | 13 | 1 | 12 |
| Spectra-AASIST | mp3_bitrate16 | 0.052 | 0.008 | -0.044 | +0.0452 | 11 | 0 | 11 |
| Spectra-AASIST | mp3_bitrate32 | 0.052 | 0.048 | -0.004 | +0.0064 | 9 | 4 | 5 |
| Spectra-AASIST | reverb_rt600.3_seed307 | 0.052 | 0.248 | +0.196 | -0.2023 | 57 | 53 | 4 |
| Spectra-AASIST | reverb_rt600.9_seed307 | 0.052 | 0.392 | +0.340 | -0.3488 | 93 | 89 | 4 |
| Spectra-AASIST | lowpass_cutoff2000 | 0.052 | 0.052 | +0.000 | -0.0010 | 12 | 6 | 6 |
| Spectra-AASIST | lowpass_cutoff3400 | 0.052 | 0.056 | +0.004 | -0.0026 | 7 | 4 | 3 |
