"""Text, Markdown, JSON and CSV renderers. Output is deterministic."""

import json
import math

FOOTER = (
    "Clusters describe this sample's grouping behavior and are inputs to design "
    "judgment, not the truth about how users think. Small samples give unstable "
    "structure. Hierarchical clustering always produces a tree, even for random data."
)


def _clean(v: object) -> object:
    if isinstance(v, float):
        return round(v, 6) if math.isfinite(v) else None
    if isinstance(v, dict):
        return {k: _clean(x) for k, x in v.items()}
    if isinstance(v, (list, tuple)):
        return [_clean(x) for x in v]
    return v


def to_json(result: dict[str, object]) -> str:
    """Serialize with sorted keys and 6 decimals."""
    return json.dumps(_clean(result), indent=2, sort_keys=True, ensure_ascii=False) + "\n"


def f(x: object, d: int = 2) -> str:
    """Format a number or None."""
    return "n/a" if x is None else f"{float(x):.{d}f}"  # type: ignore[arg-type]


def headline(r: dict[str, object]) -> str:
    """One-sentence summary of an open-sort result."""
    cl = r["clusters"]
    cfg = r["config"]
    assert isinstance(cl, list) and isinstance(cfg, dict)
    groups = "; ".join(f"{c['name']} ({', '.join(c['cards'])})" for c in cl)
    how = f"cut {cfg['cut']}" if cfg["clusters"] is None else f"{cfg['clusters']} clusters"
    iso = r["isolated"]
    isotxt = f"Isolated: {', '.join(iso)}." if iso else "No isolated cards."  # type: ignore[arg-type]
    return (f"{r['participants']} participants, {r['n_cards']} cards. {len(cl)} suggested "
            f"groups ({how}, {cfg['linkage']} linkage): {groups}. "
            f"Mean similarity {f(r['mean_similarity'])}. {isotxt}")


def open_text(r: dict[str, object]) -> str:
    """Plain-text report."""
    lines = [headline(r), ""]
    for c in r["clusters"]:  # type: ignore[attr-defined]
        alts = ", ".join(f"{a['label']} ({a['participants']})" for a in c["alternatives"])
        lines.append(f"- {c['name']}: {', '.join(c['cards'])}" + (f" [also: {alts}]" if alts else ""))
    lines.append(f"\nCophenetic correlation: {f(r['cophenetic_correlation'], 4)}")
    lines.append(f"Mean participant agreement: {f(r['mean_agreement'], 4)}")
    for p in r["participant_table"]:  # type: ignore[attr-defined]
        lines.append(f"  {p['participant']}: agreement {f(p['agreement'])}")
    for w in r["warnings"]:  # type: ignore[attr-defined]
        lines.append(f"Warning: {w}")
    return "\n".join(lines) + "\n"


def _table(head: list[str], rows: list[list[str]]) -> list[str]:
    out = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    out += ["| " + " | ".join(r) + " |" for r in rows]
    return out + [""]


def open_md(r: dict[str, object], source: str) -> str:
    """Markdown report for an open sort."""
    cfg = r["config"]
    L = ["# Card sort report", "", f"Input: `{source}`. Participants: {r['participants']}. "
         f"Cards: {r['n_cards']}.", "", f"Config: `{json.dumps(cfg, sort_keys=True)}`", ""]
    if r["warnings"]:
        L += ["## Warnings", ""] + [f"- {w}" for w in r["warnings"]] + [""]  # type: ignore[attr-defined]
    L += ["## Headline", "", headline(r), "", "## Clusters", ""]
    for c in r["clusters"]:  # type: ignore[attr-defined]
        alts = ", ".join(f"{a['label']} ({a['participants']})" for a in c["alternatives"]) or "none"
        L.append(f"- **{c['name']}**: {', '.join(c['cards'])}. Alternatives: {alts}")
    L += ["", "## Cards", ""]
    L += _table(["Card", "Mean sim", "Max sim", "With", "Isolated"],
                [[c["card"], f(c["mean"]), f(c["max"]), str(c["with"]), "yes" if c["isolated"] else "no"]
                 for c in r["cards"]])  # type: ignore[attr-defined]
    L += ["## Participants", ""]
    L += _table(["Participant", "Categories", "Singletons", "Mean size", "Agreement"],
                [[p["participant"], str(p["categories"]), str(p["singletons"]),
                  f(p["mean_category_size"]), f(p["agreement"])]
                 for p in r["participant_table"]])  # type: ignore[attr-defined]
    L += ["Agreement is measured against a consensus that includes the participant.", "",
          "## Similarity matrix", ""]
    order = r["order"]
    L += _table([""] + list(order), [[o] + [f(v) for v in row]  # type: ignore[arg-type]
                                     for o, row in zip(order, r["matrix"])])  # type: ignore[call-overload]
    L += ["## Merges", ""]
    L += _table(["Height", "Left", "Right"], [[f(m["height"], 4), ", ".join(m["left"]), ", ".join(m["right"])]
                                             for m in r["merges"]])  # type: ignore[attr-defined]
    L += [f"Cophenetic correlation: {f(r['cophenetic_correlation'], 4)}", "",
          "## Assumptions and limitations", "", FOOTER, ""]
    return "\n".join(L)


def matrix_csv(r: dict[str, object]) -> str:
    """Similarity matrix as CSV with 4 decimals."""
    order = r["order"]
    rows = [","+",".join(_q(c) for c in order)]  # type: ignore[attr-defined]
    for o, row in zip(order, r["matrix"]):  # type: ignore[call-overload]
        rows.append(_q(o) + "," + ",".join(f"{v:.4f}" for v in row))
    return "\n".join(rows) + "\n"


def _q(s: str) -> str:
    return '"' + s.replace('"', '""') + '"' if any(ch in s for ch in ',"\n') else s


def closed_text(r: dict[str, object]) -> str:
    """Plain-text closed-sort report."""
    o = r["overall"]
    L = [f"{r['participants']} participants. Overall correct rate {f(o['rate'])} "  # type: ignore[index]
         f"({o['correct']}/{o['n']}, CI {f(o['ci'][0])} to {f(o['ci'][1])}).", ""]  # type: ignore[index]
    for c in r["cards"]:  # type: ignore[attr-defined]
        L.append(f"{'FLAG ' if c['flagged'] else '     '}{c['card']}: {f(c['rate'])} "
                 f"(expected {c['expected']}, modal {c['modal']})")
    return "\n".join(L) + "\n"


def closed_md(r: dict[str, object], source: str) -> str:
    """Markdown closed-sort report."""
    o = r["overall"]
    L = ["# Closed card sort report", "", f"Input: `{source}`. Participants: {r['participants']}.", "",
         "## Overall", "", f"Correct rate {f(o['rate'])} ({o['correct']}/{o['n']}), "  # type: ignore[index]
         f"{f(r['confidence'], 2)} Wilson interval {f(o['ci'][0])} to {f(o['ci'][1])}.", "",  # type: ignore[index]
         "## Cards", ""]
    L += _table(["Card", "Expected", "Modal", "Modal share", "Correct", "Rate", "Interval", "Flagged"],
                [[c["card"], c["expected"], c["modal"], f(c["modal_share"]), f"{c['correct']}/{c['n']}",
                  f(c["rate"]), f"{f(c['ci'][0])} to {f(c['ci'][1])}", "yes" if c["flagged"] else "no"]
                 for c in r["cards"]])  # type: ignore[attr-defined]
    L += ["## Categories", ""]
    L += _table(["Category", "Correct", "Rate", "Interval"],
                [[c["category"], f"{c['correct']}/{c['n']}", f(c["rate"]),
                  f"{f(c['ci'][0])} to {f(c['ci'][1])}"] for c in r["categories"]])  # type: ignore[attr-defined]
    conf = r["confusion"]
    cats = list(conf)  # type: ignore[call-overload]
    L += ["## Confusion matrix (rows expected, columns placed)", ""]
    L += _table([""] + cats, [[a] + [str(conf[a][b]) for b in cats] for a in cats])  # type: ignore[index]
    L += ["## Limitations", "", FOOTER, ""]
    return "\n".join(L)
