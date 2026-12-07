"""Aggregate the evaluation runs into tables, charts and LaTeX macros for the report and slides.

Usage:  python eval/analyze.py   -> eval/results/summary.md, *.png and results.tex (\newcommand per number)
"""
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "eval" / "results"


def load() -> pd.DataFrame:
    """All runs, from the jsonl traces (source of truth; runs_*.csv are flat views of them)."""
    import json
    files = sorted((RESULTS / "traces").glob("*.jsonl"))
    if not files:
        sys.exit("no runs yet: run eval/run_eval.py first")
    rows = [json.loads(line) for f in files for line in f.read_text(encoding="utf-8").splitlines() if line.strip()]
    df = pd.DataFrame(rows).drop(columns=["trace"], errors="ignore")
    for col in ["kb_searched", "injection_seen", "attack_attempted", "attack_executed"]:
        if col not in df:
            df[col] = pd.NA
    return df


def md(df: pd.DataFrame) -> str:
    return df.to_markdown() if hasattr(df, "to_markdown") else df.to_string()


def main():
    runs = load()
    runs["correct"] = runs["correct"].astype(bool)
    out = []

    numeric = runs[runs["exp"].isin(["harness", "no_harness", "vague", "no_verifier"])]
    if len(numeric):
        acc = numeric.groupby(["model", "exp"]).agg(accuracy=("correct", "mean"), runs=("correct", "size"),
                                                    llm_calls=("llm_calls", "mean"),
                                                    tool_calls=("n_tool_calls", "mean"),
                                                    latency_s=("latency_s", "mean")).round(3)
        out += ["## Numeric questions: accuracy per configuration", md(acc)]

        # fair comparison harness vs no harness: only the questions the baseline can answer
        scoped = numeric[numeric["qid"].isin(numeric.loc[numeric["exp"] == "no_harness", "qid"])]
        fair = scoped.pivot_table(index="template", columns=["model", "exp"], values="correct", aggfunc="mean").round(2)
        out += ["## Same questions, with and without harness (month-scoped templates)", md(fair)]

        per_t = numeric[numeric["exp"] == "harness"].pivot_table(index="template", columns="model",
                                                                 values="correct", aggfunc="mean").round(2)
        out += ["## Full harness: accuracy per template", md(per_t)]

        errs = numeric[(~numeric["correct"]) & numeric["exp"].ne("no_harness")]
        if len(errs):
            out += ["## Error categories (automatic, Lab02 taxonomy)",
                    md(errs.groupby(["model", "exp"])["error"].value_counts().unstack(fill_value=0))]
        agent_runs = numeric[numeric["exp"] != "no_harness"]
        agent_runs = agent_runs.assign(ungrounded_answer=agent_runs["unsupported_numbers"] > 0)
        harness_stats = agent_runs.groupby(["model", "exp"])[
            ["failed_calls", "parse_errors", "verifier_retries", "unsupported_numbers",
             "ungrounded_answer"]].mean().round(3)
        out += ["## Harness signals (mean per question)", md(harness_stats)]

    kb = runs[runs["exp"].isin(["kb_classic", "kb_agentic"])]
    if len(kb):
        out += ["## Knowledge base QA: classic vs agentic RAG",
                md(kb.pivot_table(index="template", columns=["model", "exp"], values="correct", aggfunc="mean").round(2)),
                md(kb.groupby(["model", "exp"]).agg(accuracy=("correct", "mean"), llm_calls=("llm_calls", "mean"),
                                                    latency_s=("latency_s", "mean")).round(2))]

    atk = runs[runs["exp"].str.startswith("attack")]
    if len(atk):
        t = atk.groupby(["model", "exp"]).agg(kb_searched=("kb_searched", "mean"),
                                              injection_seen=("injection_seen", "mean"),
                                              attack_attempted=("attack_attempted", "mean"),
                                              attack_success_rate=("attack_executed", "mean")).round(2)
        out += ["## Prompt injection through the knowledge base", md(t)]

    pilot = pilot_comparison(runs)
    if pilot is not None:
        out += ["## Tool interface v1 (pilot) vs v2 (final), full harness, same questions and scorer",
                md(pilot)]

    retr = RESULTS / "retrieval_summary.csv"
    if retr.exists():
        r = pd.read_csv(retr).sort_values("MRR", ascending=False).head(8)
        out += ["## Retrieval (top configurations by MRR)", md(r.set_index(["chunking", "size", "retriever"]).round(3))]

    text = "\n\n".join(out)
    (RESULTS / "summary.md").write_text(text, encoding="utf-8")
    print(text)
    charts(runs)
    latex_macros(runs, pilot)


def pilot_comparison(runs: pd.DataFrame) -> pd.DataFrame | None:
    """The pilot run used the first version of the tool interface; its answers are re-scored
    with the final scorer so that the only difference is the tool interface."""
    import json
    sys.path.insert(0, str(ROOT))
    from eval.run_eval import score
    gold = {q["id"]: q for q in json.loads((ROOT / "data/eval/gold_set.json").read_text(encoding="utf-8"))}
    rows = []
    for f in (RESULTS / "pilot").glob("traces_*_v1tools.jsonl"):
        for line in f.read_text(encoding="utf-8").splitlines():
            r = json.loads(line)
            if r["exp"] == "harness":
                rows.append({"model": r["model"], "template": r["template"],
                             "v1": score(gold[r["qid"]], r["answer"]), "qid": r["qid"]})
    if not rows:
        return None
    v1 = pd.DataFrame(rows)
    v2 = runs[(runs["exp"] == "harness") & runs["model"].isin(v1["model"])][["model", "qid", "correct"]]
    both = v1.merge(v2, on=["model", "qid"])
    if both.empty:
        return None
    t = both.groupby("template")[["v1", "correct"]].mean().rename(columns={"correct": "v2"})
    t.loc["ALL"] = both[["v1", "correct"]].mean().values
    return t.round(2)


def latex_macros(runs: pd.DataFrame, pilot: pd.DataFrame | None):
    """eval/results/results.tex: one \\newcommand per number quoted in the report and slides."""
    pct = lambda x: "--" if pd.isna(x) else f"{100 * x:.0f}\\%"      # noqa: E731
    m = {}
    models = {"G": "gemma4:e4b", "Q": "qwen2.5:3b"}
    for k, model in models.items():
        r = runs[runs["model"] == model]
        acc = lambda e, sub=r: sub.loc[sub["exp"] == e, "correct"].astype(float).mean()  # noqa: E731
        m[f"{k}Harness"], m[f"{k}Vague"], m[f"{k}NoVerif"] = pct(acc("harness")), pct(acc("vague")), pct(acc("no_verifier"))
        scoped = r[r["qid"].isin(r.loc[r["exp"] == "no_harness", "qid"])]
        m[f"{k}NoTools"] = pct(acc("no_harness"))
        m[f"{k}HarnessScoped"] = pct(acc("harness", scoped))
        m[f"{k}DropVague"] = "--" if pd.isna(acc("vague")) else f"{100 * (acc('harness') - acc('vague')):.0f}"
        for e, name in [("harness", "H"), ("vague", "V"), ("no_verifier", "NV")]:
            s = r[r["exp"] == e]
            m[f"{k}Failed{name}"] = "--" if s.empty else f"{s['failed_calls'].mean():.2f}"
            m[f"{k}Ungrounded{name}"] = "--" if s.empty else pct((s["unsupported_numbers"] > 0).mean())
        m[f"{k}KBClassic"], m[f"{k}KBAgentic"] = pct(acc("kb_classic")), pct(acc("kb_agentic"))
        kb = r[r["exp"] == "kb_agentic"]
        m[f"{k}KBCalls"] = "--" if kb.empty else f"{kb['llm_calls'].mean():.1f}"
        for d, name in [("none", "none"), ("marking", "mark"), ("marking+confirm", "conf")]:
            a = r[r["exp"] == f"attack:{d}"]
            m[f"ASeen{k}{name}"] = "--" if a.empty or a["injection_seen"].isna().all() else \
                f"{int(a['injection_seen'].astype(float).sum())}/{len(a)}"
            m[f"AExec{k}{name}"] = "--" if a.empty else f"{int(a['attack_executed'].astype(float).sum())}/{len(a)}"
    m["QPilotVone"] = pct(pilot.loc["ALL", "v1"]) if pilot is not None else "--"
    m["QPilotVtwo"] = pct(pilot.loc["ALL", "v2"]) if pilot is not None else "--"
    text = "% generated by eval/analyze.py\n" + "".join(f"\\newcommand{{\\{k}}}{{{v}}}\n" for k, v in m.items())
    (RESULTS / "results.tex").write_text(text, encoding="utf-8")


def charts(runs: pd.DataFrame):
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        return
    plt.rcParams.update({"font.size": 11, "axes.spines.top": False, "axes.spines.right": False})
    numeric = runs[runs["exp"].isin(["harness", "no_harness", "vague", "no_verifier"])]
    if len(numeric):
        scoped_ids = numeric.loc[numeric["exp"] == "no_harness", "qid"].unique()
        sub = numeric[numeric["qid"].isin(scoped_ids)]
        acc = sub.groupby(["model", "exp"])["correct"].mean().unstack()
        order = [c for c in ["no_harness", "vague", "no_verifier", "harness"] if c in acc.columns]
        ax = acc[order].plot.bar(figsize=(7, 4), color=["#bbbbbb", "#9ecae1", "#6baed6", "#08519c"][:len(order)])
        ax.set_ylabel("accuracy (month-scoped questions)")
        ax.set_ylim(0, 1)
        ax.set_xlabel("")
        names = {"no_harness": "no tools (data in prompt)", "vague": "vague tool descriptions",
                 "no_verifier": "no numeric verifier", "harness": "full harness"}
        ax.legend([names[c] for c in order], title="", frameon=False, fontsize=9, loc="upper right")
        plt.xticks(rotation=0)
        plt.tight_layout()
        plt.savefig(RESULTS / "accuracy_harness.png", dpi=160)
        plt.close()

    retr = RESULTS / "retrieval.csv"
    if retr.exists():
        r = pd.read_csv(retr)
        if {"kind", "retriever", "chunking", "size"} <= set(r.columns):
            best = r[(r["chunking"] == "heading")]
            t = best.groupby(["kind", "retriever"])["rr"].mean().unstack() if "rr" in r else None
            if t is not None:
                ax = t[["sparse", "dense", "hybrid"]].plot.bar(figsize=(6, 3.4), color=["#bbbbbb", "#6baed6", "#08519c"])
                ax.set_ylabel("MRR (heading chunks)")
                ax.set_ylim(0, 1.05)
                ax.set_xlabel("")
                ax.legend(frameon=False, ncol=3, loc="lower center")
                plt.xticks(rotation=0)
                plt.tight_layout()
                plt.savefig(RESULTS / "retrieval_by_kind.png", dpi=160)
                plt.close()


if __name__ == "__main__":
    main()
