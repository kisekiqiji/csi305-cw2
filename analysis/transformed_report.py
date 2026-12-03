"""Transformation-attack analysis: per-track tables + figures from paired_summary.csv.

Track A view = bonafide rows (FPR, false alarms, score shift up).
Track B view = spoof rows    (FNR, spof detection rate, score shift down).

Usage:
    python analysis/transformed_report.py [results/transformed] [analysis/out]
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent.parent
RES = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "results" / "transformed"
OUT = Path(sys.argv[2]) if len(sys.argv) > 2 else ROOT / "analysis" / "out"
OUT.mkdir(parents=True, exist_ok=True)

LABELS = {"aasist": "AASIST", "spectra_aasist": "Spectra-AASIST", "spectra_0": "Spectra-0"}
COLORS = {"aasist": "#1f77b4", "spectra_aasist": "#2ca02c", "spectra_0": "#d62728"}
MODELS = ["aasist", "spectra_aasist", "spectra_0"]

TYPE_ORDER = ["noise", "mp3", "reverb", "lowpass", "resample", "speed", "pitch",
              "highpass", "bandpass", "denoise", "clip"]


def condition_type(name):
    return name.split("_")[0]


def short_label(name):
    """noise_snr20_seed307 -> 'noise 20dB'"""
    parts = name.split("_")
    t = parts[0]
    rest = [p for p in parts[1:] if not p.startswith("seed")]
    if t == "noise" and rest:
        return f"noise\n{rest[0].replace('snr', '')}dB"
    if t == "mp3" and rest:
        return f"mp3\n{rest[0].replace('bitrate', '')}kb/s"
    if t == "reverb" and rest:
        return f"reverb\nRT60={rest[0].replace('rt60', '')}s"
    if t == "lowpass" and rest:
        return f"lowpass\n{rest[0].replace('cutoff', '')}Hz"
    if t == "resample" and rest:
        return f"resample\n{rest[0].replace('rate', '')}Hz"
    return name


ps = pd.read_csv(RES / "paired_summary.csv")
ps["model_label"] = ps["model"].map(LABELS)
conds = sorted(ps["condition"].unique(),
               key=lambda c: (TYPE_ORDER.index(condition_type(c))
                              if condition_type(c) in TYPE_ORDER else 99, c))
print(f"conditions ({len(conds)}): {conds}")
print(f"pairs per row group: {sorted(ps['pairs'].unique())}")

# ---------------------------------------------------------------- long table
rows = []
for _, r in ps.iterrows():
    is_bona = r["label"] == "bonafide"
    rows.append({
        "track": "A (bonafide)" if is_bona else "B (spoof)",
        "model": r["model_label"],
        "condition": r["condition"],
        "pairs": r["pairs"],
        "clean_err_rate": r["clean_fpr"] if is_bona else r["clean_fnr"],
        "transformed_err_rate": r["transformed_fpr"] if is_bona else r["transformed_fnr"],
        "delta": (r["transformed_fpr"] if is_bona else r["transformed_fnr"])
                 - (r["clean_fpr"] if is_bona else r["clean_fnr"]),
        "mean_score_shift": r["mean_score_shift"],
        "label_flips": r["label_flip_count"],
        "new_errors": r["new_error_count"],
        "corrected": r["corrected_error_count"],
        "already_wrong": r["already_wrong_count"],
    })
long = pd.DataFrame(rows).sort_values(["track", "model", "condition"],
                                      key=lambda s: s.map(lambda x: conds.index(x) if x in conds else 0)
                                      if s.name == "condition" else s)
long.to_csv(OUT / "attacked_paired_long.csv", index=False, float_format="%.4f")

# ---------------------------------------------------------------- markdown tables
def md_table(df, track, metric_name):
    sub = df[df.track == track]
    out = [f"### {track} — {metric_name}", "",
           "| Detector | Condition | Clean | Transformed | Delta | Mean score shift | Flips | New errors | Corrected |",
           "|---|---|---|---|---|---|---|---|---|"]
    for _, r in sub.iterrows():
        out.append(f"| {r.model} | {r.condition} | {r.clean_err_rate:.3f} | {r.transformed_err_rate:.3f} "
                   f"| {r.delta:+.3f} | {r.mean_score_shift:+.4f} | {r.label_flips} | {r.new_errors} "
                   f"| {r.corrected} |")
    return "\n".join(out)

md = ["# Transformation attack — paired results (clean vs transformed, same files)", "",
      "Fake/spoof is the positive class; threshold fixed at 0.5; paired score shift = transformed score - clean score (higher = more fake-like).", "",
      md_table(long, "A (bonafide)", "false-positive rate (FPR)"),
      "",
      md_table(long, "B (spoof)", "false-negative rate (FNR) / spoof detection rate = 1 - FNR"),
      ""]
(OUT / "attacked_paired_tables.md").write_text("\n".join(md), encoding="utf-8")

# ---------------------------------------------------------------- figures
def grouped_bars(track, value, ylabel, title, fname):
    sub_all = long[long.track == track]
    fig, ax = plt.subplots(figsize=(11, 4.2))
    x = np.arange(len(conds))
    w = 0.26
    for i, model in enumerate(MODELS):
        sub = sub_all[sub_all.model == LABELS[model]].set_index("condition")
        vals = [float(sub.loc[c, value]) if c in sub.index else np.nan for c in conds]
        ax.bar(x + (i - 1) * w, vals, w, label=LABELS[model], color=COLORS[model], alpha=0.9)
    clean_level = sub_all["clean_err_rate"].mean()
    ax.axhline(clean_level, color="grey", ls="--", lw=1, label="mean clean level")
    ax.set_xticks(x)
    ax.set_xticklabels([short_label(c) for c in conds], fontsize=8)
    ax.set_ylabel(ylabel)
    ax.set_title(title, fontsize=11)
    ax.legend(fontsize=8)
    ax.grid(axis="y", alpha=0.25)
    fig.tight_layout()
    fig.savefig(OUT / fname, dpi=200)
    plt.close(fig)


grouped_bars("A (bonafide)", "transformed_err_rate", "FPR",
             "Track A view: false-positive rate on real speech (250 files)", "fig_trackA_fpr.png")
grouped_bars("B (spoof)", "transformed_err_rate", "FNR",
             "Track B view: false-negative rate on fake speech (250 files)", "fig_trackB_fnr.png")
