"""
Sensational hooks in fear vs. non-fear videos.

Counts the share of videos whose transcript or description contains each family of
fear hooks (regex, case-insensitive), by LLM label, with the ratio and a
two-proportion z-test (Holm-corrected). Also writes example snippets per hook from
fear videos for paraphrasing in the paper.

Output: results/fear_hooks_master.md, results/tables/fear_hooks_master.csv
"""

from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import norm
from statsmodels.stats.multitest import multipletests

ROOT = Path(__file__).resolve().parents[1]

HOOKS = {
    "Toxic / poison": r"\btoxic\b|\btoxins?\b|\bpoison(?:ed|ous|ing)?\b",
    "Never / stop eating": r"\bnever (?:eat|buy|drink)\b|\bstop (?:eating|drinking|buying)\b|\bdon'?t (?:ever )?eat\b|\bavoid (?:these|this|at all costs)\b",
    "Banned elsewhere": r"\bbanned in\b|\bbanned (?:across|throughout)\b|\bother countries ban\b",
    "Hidden truth": r"don'?t want you to know|they (?:don'?t|won'?t) tell you|nobody(?: is)? talking about|\bexposed\b|\bthe truth about\b|\bhiding\b",
    "Cancer / killing you": r"\bcauses? cancer\b|\bcancer[- ]causing\b|\bcarcinogen(?:ic|s)?\b|\bkill(?:ing)? you\b|\bslowly killing\b",
    "Urgency / shock hook": r"watch (?:until|till|to) the end|before it'?s too late|\bshocking\b|\bwill shock you\b|\bthrow (?:it|this|them) (?:away|out)\b",
    "Industry / regulator distrust": r"\bbig (?:food|pharma)\b|\bfood industry\b|\bfda (?:allows|approved|approves|doesn'?t)\b|\bthe government\b",
}


def main():
    v = pd.read_csv(ROOT / "data/master/videos_master.csv", dtype={"video_id": str},
                    usecols=["video_id", "llm_label", "transcript", "desc"], low_memory=False)
    v = v[v["llm_label"].isin(["Fear", "Non-Fear"])].copy()
    v["text"] = (v["desc"].fillna("") + " \n " + v["transcript"].fillna("")).str.lower()
    n = v["llm_label"].value_counts()
    rows, examples = [], []
    for name, pat in HOOKS.items():
        hit = v["text"].str.contains(pat, regex=True)
        k = v[hit]["llm_label"].value_counts()
        kf, kn = k.get("Fear", 0), k.get("Non-Fear", 0)
        p1, p2 = kf / n["Fear"], kn / n["Non-Fear"]
        pp = (kf + kn) / n.sum()
        z = (p1 - p2) / np.sqrt(pp * (1 - pp) * (1 / n["Fear"] + 1 / n["Non-Fear"]))
        rows.append(dict(hook=name, fear_pct=100 * p1, nonfear_pct=100 * p2, ratio=p1 / p2 if p2 else np.inf,
                         h=2 * np.arcsin(np.sqrt(p1)) - 2 * np.arcsin(np.sqrt(p2)), p=2 * norm.sf(abs(z))))
        for t in v[hit & (v["llm_label"] == "Fear")]["text"].sample(min(5, int(kf)), random_state=0):
            import re
            m = re.search(pat, t)
            s = max(0, m.start() - 80)
            examples.append((name, t[s:m.end() + 80].replace("\n", " ")))
    any_hit = v["text"].str.contains("|".join(f"(?:{p})" for p in HOOKS.values()), regex=True)
    res = pd.DataFrame(rows)
    res["p_holm"] = multipletests(res["p"], method="holm")[1]
    res.to_csv(ROOT / "results/tables/fear_hooks_master.csv", index=False)
    a = v[any_hit]["llm_label"].value_counts()
    L = ["# Sensational Hooks in Fear vs. Non-Fear Videos", "",
         f"Share of videos whose description or transcript contains each hook family "
         f"(Fear n={n['Fear']:,}, Non-Fear n={n['Non-Fear']:,}). Any hook: Fear "
         f"{100 * a.get('Fear', 0) / n['Fear']:.1f}% vs. Non-Fear {100 * a.get('Non-Fear', 0) / n['Non-Fear']:.1f}%.", "",
         "| Hook | Fear % | Non-Fear % | Ratio | Cohen's h | p (Holm) |", "|---|---:|---:|---:|---:|---:|"]
    for r in res.itertuples():
        L.append(f"| {r.hook} | {r.fear_pct:.1f} | {r.nonfear_pct:.1f} | {r.ratio:.1f}x | {r.h:+.2f} | {r.p_holm:.1e} |")
    L += ["", "## Example snippets from fear videos (for paraphrasing only)", ""]
    L += [f"- **{h}**: ...{s}..." for h, s in examples]
    (ROOT / "results/fear_hooks_master.md").write_text("\n".join(L) + "\n")
    print("\n".join(L[:14]))


if __name__ == "__main__":
    main()
