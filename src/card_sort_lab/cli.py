"""Command line interface."""

import argparse
import sys
from pathlib import Path

from card_sort_lab import __version__
from card_sort_lab.analysis import Config, analyze
from card_sort_lab.closed import analyze_closed
from card_sort_lab.loader import DataError, Study, load_expected, load_sort
from card_sort_lab.report import render
from card_sort_lab.samples import write_samples


class _Parser(argparse.ArgumentParser):
    def error(self, message: str) -> None:  # type: ignore[override]
        self.print_usage(sys.stderr)
        sys.stderr.write(f"cardsort: error: {message}\n")
        raise SystemExit(2)


def _emit(text: str, out: str | None) -> None:
    if out:
        Path(out).write_text(text, encoding="utf-8", newline="\n")
    else:
        sys.stdout.write(text)


def _build() -> argparse.ArgumentParser:
    p = _Parser(prog="cardsort", description="Analyze open and closed card sorts.")
    p.add_argument("--version", action="version", version=f"cardsort {__version__}")
    sub = p.add_subparsers(dest="command", required=True, parser_class=_Parser)
    a = sub.add_parser("analyze", help="analyze an open sort")
    a.add_argument("sort_csv")
    a.add_argument("--linkage", choices=["average", "complete", "single"], default="average")
    a.add_argument("--cut", type=float)
    a.add_argument("--clusters", type=int)
    a.add_argument("--isolated-below", type=float, default=0.5)
    a.add_argument("--confidence", type=float, default=0.95)
    a.add_argument("--min-participants", type=int, default=15)
    a.add_argument("--format", choices=["text", "md", "json", "csv"], default="text")
    a.add_argument("--out")
    a.add_argument("--out-dir")
    a.add_argument("--formats", default="md,json,csv")
    c = sub.add_parser("closed", help="analyze a closed sort")
    c.add_argument("sort_csv")
    c.add_argument("--expected", required=True)
    c.add_argument("--threshold", type=float, default=0.75)
    c.add_argument("--confidence", type=float, default=0.95)
    c.add_argument("--fail-below", type=float)
    c.add_argument("--format", choices=["text", "md", "json"], default="text")
    c.add_argument("--out")
    m = sub.add_parser("matrix", help="print the similarity matrix in dendrogram order")
    m.add_argument("sort_csv")
    m.add_argument("--format", choices=["text", "md", "csv", "json"], default="text")
    m.add_argument("--out")
    v = sub.add_parser("validate", help="validate input files")
    v.add_argument("sort_csv")
    v.add_argument("--expected")
    s = sub.add_parser("sample", help="write the fictional sample studies")
    s.add_argument("--out", required=True)
    return p


def _render_open(r: dict[str, object], fmt: str, source: str) -> str:
    if fmt == "md":
        return render.open_md(r, source)
    if fmt == "json":
        return render.to_json(r)
    if fmt == "csv":
        return render.matrix_csv(r)
    return render.open_text(r)


def _matrix_text(r: dict[str, object], digits: int) -> str:
    order: list[str] = r["order"]  # type: ignore[assignment]
    w = max(len(o) for o in order)
    lines = [" " * w + "  " + "  ".join(o[:6].ljust(6) for o in order)]
    for o, row in zip(order, r["matrix"]):  # type: ignore[call-overload]
        lines.append(o.ljust(w) + "  " + "  ".join(f"{v:.{digits}f}".ljust(6) for v in row))
    return "\n".join(lines) + "\n"


def _run(args: argparse.Namespace) -> int:
    cmd = args.command
    if cmd == "sample":
        for path in write_samples(Path(args.out)):
            print(f"wrote {path}")
        return 0
    expected = load_expected(Path(args.expected)) if getattr(args, "expected", None) else None
    study: Study = load_sort(Path(args.sort_csv), expected)
    if cmd == "validate":
        print(f"OK: {len(study.participants)} participants, {len(study.cards)} cards")
        for w in study.warnings:
            print(f"warning: {w}")
        return 0
    source = Path(args.sort_csv).name
    if cmd == "closed":
        if expected is None:
            raise DataError(["--expected is required"])
        r = analyze_closed(study, expected, args.threshold, args.confidence)
        text = {"md": lambda: render.closed_md(r, source), "json": lambda: render.to_json(r)}.get(
            args.format, lambda: render.closed_text(r))()
        _emit(text, args.out)
        rate = r["overall"]["rate"]  # type: ignore[index]
        if args.fail_below is not None and rate < args.fail_below - 1e-9:
            sys.stderr.write(f"overall correct rate {rate:.4f} is below {args.fail_below}\n")
            return 3
        return 0
    if cmd == "analyze" and args.cut is not None and args.clusters is not None:
        sys.stderr.write("cardsort: error: use either --cut or --clusters, not both\n")
        return 2
    if cmd == "analyze" and args.cut is not None and not 0 <= args.cut <= 1:
        sys.stderr.write("cardsort: error: --cut must be between 0 and 1\n")
        return 2
    cfg = Config(
        linkage=getattr(args, "linkage", "average"), cut=getattr(args, "cut", None),
        clusters=getattr(args, "clusters", None),
        isolated_below=getattr(args, "isolated_below", 0.5),
        confidence=getattr(args, "confidence", 0.95),
        min_participants=getattr(args, "min_participants", 15),
    )
    try:
        r = analyze(study, cfg)
    except ValueError as exc:
        sys.stderr.write(f"cardsort: error: {exc}\n")
        return 2
    if cmd == "matrix":
        if args.format == "csv":
            text = render.matrix_csv(r)
        elif args.format == "json":
            text = render.to_json({"order": r["order"], "matrix": r["matrix"]})
        elif args.format == "md":
            text = render.open_md(r, source).split("## Similarity matrix\n\n")[1].split("## Merges")[0]
        else:
            text = _matrix_text(r, 2)
        _emit(text, args.out)
        return 0
    if args.out_dir:
        outdir = Path(args.out_dir)
        outdir.mkdir(parents=True, exist_ok=True)
        for fmt in (x.strip() for x in args.formats.split(",")):
            if fmt not in ("md", "json", "csv", "text"):
                sys.stderr.write(f"cardsort: error: unsupported format {fmt}\n")
                return 2
            ext = {"text": "txt"}.get(fmt, fmt)
            _emit(_render_open(r, fmt, source), str(outdir / f"{Path(args.sort_csv).stem}.{ext}"))
        return 0
    _emit(_render_open(r, args.format, source), args.out)
    return 0


def main(argv: list[str] | None = None) -> int:
    """Run the CLI and return the exit code."""
    try:
        args = _build().parse_args(argv)
    except SystemExit as exc:
        return int(exc.code) if isinstance(exc.code, int) else 0
    try:
        return _run(args)
    except DataError as exc:
        for problem in exc.problems:
            sys.stderr.write(f"error: {problem}\n")
        return 1
