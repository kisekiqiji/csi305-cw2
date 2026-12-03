"""Baseline analysis: tables + figures from results/baseline/.

Reads the saved predictions (never modifies them) and writes
analysis/out/*.csv|*.md|*.png.

Usage:
    python analysis/baseline_report.py
    python analysis/baseline_report.py results/baseline analysis/out
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent.parent
RESULTS = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "results" / "baseline"
OUT = Path(sys.argv[2]) if len(sys.argv) > 2 else ROOT / "analysis" / "out"
OUT.mkdir(parents=True, exist_ok=True)

MODELS = ["aasist", "spectra_aasist", "spectra_0"]
LABELS = {"aasist": "AASIST", "spectra_aasist": "Spectra-AASIST", "spectra_0": "Spectra-0"}
COLORS = {"aasist": "#1f77b4", "spectra_aasist": "#2ca02c", "spectra_0": "#d62728"}

df = pd.read_csv(RESULTS / "predictions.csv")
df["correct"] = df["predicted_label"] == df["label"]

print(f"predictions: {len(df)} rows, models={sorted(df['model'].unique())}")
counts = df.groupby("model").size().to_dict()
assert all(v == 500 for v in counts.values()), f"each model needs 500 rows, got {counts}"
assert df["score"].between(0, 1).all(), "scores must be within [0, 1]"

# ---------------------------------------------------------------- 1. metric table
def metrics(g):
    tp = int(((g.label == "spoof") & (g.predicted_label == "spoof")).sum())
    tn = int(((g.label == "bonafide") & (g.predicted_label == "bonafide")).sum())
    fp = int(((g.label == "bonafide") & (g.predicted_label == "spoof")).sum())
    fn = int(((g.label == "spoof") & (g.predicted_label == "bonafide")).sum())
    return dict(tp=tp, tn=tn, fp=fp, fn=fn,
                accuracy=(tp + tn) / max(tp + tn + fp + fn, 1),
                fpr=fp / max(fp + tn, 1), fnr=fn / max(fn + tp, 1),
                spoof_detection_rate=tp / max(tp + fn, 1))

rows = []
for model in MODELS:
    g = df[df.model == model]
    r = metrics(g)
    r["model"] = LABELS[model]
    r["eer_reported"] = float(pd.read_csv(RESULTS / "metrics.csv")
                              .query("model == @model")["eer"].iloc[0])
    rows.append(r)
table = pd.DataFrame(rows)[["model", "tp", "tn", "fp", "fn", "accuracy", "fpr", "fnr",
                            "spoof_detection_rate", "eer_reported"]]
table.to_csv(OUT / "baseline_table.csv", index=False, float_format="%.4f")

md = ["| Detector | TP | TN | FP | FN | Accuracy | FPR | FNR | Spoof detection rate | EER |",
      "|---|---|---|---|---|---|---|---|---|---|"]
for _, r in table.iterrows():
    md.append(f"| {r.model} | {r.tp} | {r.tn} | {r.fp} | {r.fn} | {r.accuracy:.3f} | "
              f"{r.fpr:.3f} | {r.fnr:.3f} | {r.spoof_detection_rate:.3f} | {r.eer_reported:.3f} |")
(OUT / "baseline_table.md").write_text("\n".join(md) + "\n", encoding="utf-8")
print("\n".join(md))

# ---------------------------------------------------------------- 2. per-codec FPR
bon = df[df.label == "bonafide"]
by_codec = (bon.groupby(["model", "codec"])
              .apply(lambda g: pd.Series({"n": len(g), "fp": int((g.predicted_label == "spoof").sum()),
                                          "fpr": float((g.predicted_label == "spoof").mean())}),
                     include_groups=False)
              .reset_index())
by_codec["model"] = by_codec["model"].map(LABELS)
by_codec.to_csv(OUT / "baseline_fpr_by_codec.csv", index=False, float_format="%.4f")
print("\nFPR by codec (bonafide, n=250):")
print(by_codec.pivot(index="codec", columns="model", values="fpr").round(3).to_string())

# ---------------------------------------------------------------- 4. per-attack FNR
spo = df[df.label == "spoof"]
by_attack = (spo.groupby(["model", "attack_id"])
                .apply(lambda g: pd.Series({"n": len(g), "fn": int((g.predicted_label == "bonafide").sum()),
                                            "fnr": float((g.predicted_label == "bonafide").mean())}),
                       include_groups=False)
                .reset_index())
by_attack["model"] = by_attack["model"].map(LABELS)
by_attack.to_csv(OUT / "baseline_fnr_by_attack.csv", index=False, float_format="%.4f")
print("\nFNR by attack (spoof, n=250):")
print(by_attack.pivot(index="attack_id", columns="model", values="fnr").round(3).to_string())

# ---------------------------------------------------------------- 5. gender split
gen = (df.groupby(["model", "label", "gender"])
         .apply(lambda g: pd.Series({"n": len(g), "error_rate": float((~g.correct).mean())}),
                include_groups=False)
         .reset_index())
gen["model"] = gen["model"].map(LABELS)
gen.to_csv(OUT / "baseline_error_by_gender.csv", index=False, float_format="%.4f")
print("\nerror rate by label x gender:")
print(gen.pivot_table(index=["label", "gender"], columns="model", values="error_rate").round(3).to_string())

# ---------------------------------------------------------------- 6. error overlap
wide = df.pivot_table(index="sample_id", columns="model", values="correct", aggfunc="first")
wide["label"] = df.groupby("sample_id")["label"].first()
wide["n_wrong"] = (~wide[MODELS]).sum(axis=1)
overlap = wide.groupby(["label", "n_wrong"]).size().unstack(fill_value=0)
overlap.to_csv(OUT / "baseline_error_overlap.csv")
print("\nnumber of samples wrong in exactly k detectors:")
print(overlap.to_string())

# ---------------------------------------------------------------- 7. score histograms
fig, axes = plt.subplots(1, 3, figsize=(13, 3.4), sharey=True)
bins = np.linspace(0, 1, 41)
for ax, model in zip(axes, MODELS):
    g = df[df.model == model]
    ax.hist(g[g.label == "bonafide"]["score"], bins=bins, alpha=0.65,
            label=f"bonafide (n={int((g.label=='bonafide').sum())})", color="#4c72b0")
    ax.hist(g[g.label == "spoof"]["score"], bins=bins, alpha=0.65,
            label=f"spoof (n={int((g.label=='spoof').sum())})", color="#c44e52")
    ax.axvline(0.5, color="black", lw=1.2, ls="--")
    ax.set_title(LABELS[model], fontsize=11)
    ax.set_xlabel("P(spoof)  [threshold 0.5]")
    ax.set_yscale("log")
    ax.legend(fontsize=8, loc="upper center")
axes[0].set_ylabel("files (log scale)")
fig.suptitle("Clean baseline score distributions", fontsize=12)
fig.tight_layout()
fig.savefig(OUT / "baseline_score_hist.png", dpi=200)

# ---------------------------------------------------------------- 8. FPR by codec figure
piv = by_codec.pivot(index="codec", columns="model", values="fpr")
order = sorted(piv.index, key=lambda c: (c == "-", c))
piv = piv.loc[order]
fig, ax = plt.subplots(figsize=(10, 3.8))
x = np.arange(len(piv.index))
w = 0.26
for i, model_name in enumerate(["AASIST", "Spectra-AASIST", "Spectra-0"]):
    key = {v: k for k, v in LABELS.items()}[model_name]
    ax.bar(x + (i - 1) * w, piv[model_name].values, w, label=model_name, color=COLORS[key], alpha=0.9)
ax.set_xticks(x)
ax.set_xticklabels(piv.index, fontsize=9)
ax.set_ylabel("FPR on real speech")
ax.set_xlabel("codec condition of the bonafide files (C01-C11 are ASVspoof 5 codecs)")
ax.set_title("Part 1 finding: AASIST is near-ceiling everywhere; Spectra models collapse on C04 and C07",
             fontsize=10)
ax.axhline(0.5, color="grey", ls=":", lw=1)
ax.legend(fontsize=8)
ax.grid(axis="y", alpha=0.25)
fig.tight_layout()
fig.savefig(OUT / "baseline_fpr_by_codec.png", dpi=200)

print(f"\nfigures and tables written to {OUT}")
