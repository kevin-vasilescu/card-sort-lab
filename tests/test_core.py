"""Tests with hand-calculated expectations from the worked examples."""

import math
from pathlib import Path

import pytest

from card_sort_lab.analysis import Config, analyze
from card_sort_lab.cli import main
from card_sort_lab.closed import analyze_closed
from card_sort_lab.loader import DataError, load_expected, load_sort
from card_sort_lab.normalize import norm_label
from card_sort_lab.similarity import compute
from card_sort_lab.stats import wilson

FX = Path(__file__).parent / "fixtures" / "small"


def test_normalize() -> None:
    assert norm_label("  Fruit  &  Veg ") == "fruit & veg"
    assert norm_label("\uff26\uff32\uff35\uff29\uff34") == "fruit"


def test_wilson_three_of_four() -> None:
    lo, hi = wilson(3, 4) or (0, 0)
    assert lo == pytest.approx(0.3006, abs=1e-4)
    assert hi == pytest.approx(0.9544, abs=1e-4)


def test_wilson_four_and_five_of_five() -> None:
    assert wilson(4, 5) == pytest.approx((0.3756, 0.9638), abs=1e-4)
    assert wilson(5, 5) == pytest.approx((0.5655, 1.0), abs=1e-4)
    assert wilson(0, 0) is None


def test_pair_counts() -> None:
    sim = compute(load_sort(FX / "sort.csv"))
    # apple-banana 3, apple-carrot 1, apple-daikon 0, banana-carrot 2, banana-daikon 1, carrot-daikon 3
    assert [sim.counts[k] for k in sorted(sim.counts)] == [3, 1, 0, 2, 1, 3]


def test_open_analysis() -> None:
    r = analyze(load_sort(FX / "sort.csv"), Config())
    assert r["mean_similarity"] == pytest.approx(10 / 24)
    # r = (1/3) / sqrt(11/72)
    assert r["cophenetic_correlation"] == pytest.approx((1 / 3) / math.sqrt(11 / 72))
    assert [c["name"] for c in r["clusters"]] == ["fruit", "veg"]  # type: ignore[attr-defined]
    assert r["clusters"][1]["alternatives"] == [  # type: ignore[index]
        {"label": "other", "participants": 1}, {"label": "vegetables", "participants": 1}]
    assert [p["agreement"] for p in r["participant_table"]] == pytest.approx(  # type: ignore[attr-defined]
        [5 / 6, 5 / 6, 4 / 6, 4 / 6])
    assert r["isolated"] == []
    assert [m["height"] for m in r["merges"]] == pytest.approx([0.25, 0.25, 0.75])  # type: ignore[attr-defined]


@pytest.mark.parametrize(("linkage", "third"), [("complete", 1.0), ("single", 0.5)])
def test_linkage_third_height(linkage: str, third: float) -> None:
    r = analyze(load_sort(FX / "sort.csv"), Config(linkage=linkage))
    assert r["merges"][2]["height"] == pytest.approx(third)  # type: ignore[index]


@pytest.mark.parametrize(("cut", "k", "expected"), [
    (0.5, None, 2), (0.25, None, 2), (0.2499, None, 4), (0.75, None, 1),
    (None, 3, 3), (None, 1, 1)])
def test_cuts(cut: float | None, k: int | None, expected: int) -> None:
    r = analyze(load_sort(FX / "sort.csv"), Config(cut=cut, clusters=k))
    assert len(r["clusters"]) == expected  # type: ignore[arg-type]


def test_closed_example() -> None:
    exp = load_expected(FX / "expected.csv")
    r = analyze_closed(load_sort(FX / "closed.csv", exp), exp, 0.9)
    assert r["overall"]["rate"] == pytest.approx(0.85)  # type: ignore[index]
    assert r["confusion"] == {"fruit": {"fruit": 8, "veg": 2}, "veg": {"fruit": 1, "veg": 9}}
    assert [c["card"] for c in r["cards"] if c["flagged"]] == ["apple", "banana", "carrot"]  # type: ignore[attr-defined]
    banana = r["cards"][1]  # type: ignore[index]
    assert banana["modal"] == "fruit" and banana["modal_share"] == pytest.approx(0.8)


def write(tmp: Path, text: str) -> Path:
    path = tmp / "s.csv"
    path.write_bytes(text.encode("utf-8"))
    return path


@pytest.mark.parametrize("text", [
    "participant,category,card\nP1,a,x\nP1,a,y\nP2,a,x\n",
    "participant,category,card\nP1,a,x\nP1,a,x\n",
    "participant,category,card\nP1,,x\n",
    "participant,category,card\nP1,a,\n",
    "participant,category,card\n,a,x\n",
    "participant,card\nP1,x\n",
    "",
])
def test_invalid(tmp_path: Path, text: str) -> None:
    with pytest.raises(DataError):
        load_sort(write(tmp_path, text))


def test_unknown_closed_category(tmp_path: Path) -> None:
    exp = tmp_path / "e.csv"
    exp.write_text("card,category\nx,a\n")
    with pytest.raises(DataError, match="line 2"):
        load_sort(write(tmp_path, "participant,category,card\nP1,zzz,x\n"), load_expected(exp))


def test_bom_crlf_and_merge_warning(tmp_path: Path) -> None:
    text = "\ufeffparticipant,category,card\r\nP1,Fruit,a\r\nP1,fruit ,b\r\n"
    study = load_sort(write(tmp_path, text))
    assert study.cards == ("a", "b") and "merged" in study.warnings[0]


def test_cli_exit_codes(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    sort, closed, exp = str(FX / "sort.csv"), str(FX / "closed.csv"), str(FX / "expected.csv")
    assert main(["analyze", sort]) == 0
    assert "2 suggested groups" in capsys.readouterr().out
    assert main(["analyze", sort, "--cut", "0.5", "--clusters", "2"]) == 2
    assert main(["analyze", sort, "--clusters", "5"]) == 2
    assert main(["closed", closed, "--expected", exp]) == 0
    assert main(["closed", closed, "--expected", exp, "--fail-below", "0.9"]) == 3
    assert main(["closed", closed, "--expected", exp, "--fail-below", "0.8"]) == 0
    assert main(["validate", str(tmp_path / "missing.csv")]) == 1
    assert main(["bogus"]) == 2
    assert main(["validate", sort]) == 0
    assert main(["matrix", sort, "--format", "csv"]) == 0
    assert main(["matrix", sort]) == 0
    assert main(["matrix", sort, "--format", "md"]) == 0
    assert main(["matrix", sort, "--format", "json"]) == 0
    assert main(["analyze", sort, "--format", "md", "--out", str(tmp_path / "r.md")]) == 0
    assert main(["analyze", sort, "--out-dir", str(tmp_path / "o")]) == 0
    assert (tmp_path / "o" / "sort.json").exists()
    assert main(["closed", closed, "--expected", exp, "--format", "md"]) == 0
    assert main(["closed", closed, "--expected", exp, "--format", "json"]) == 0
    assert main(["analyze", sort, "--format", "json"]) == 0


def test_samples_promises(tmp_path: Path) -> None:
    assert main(["sample", "--out", str(tmp_path)]) == 0
    book = analyze(load_sort(tmp_path / "bookstore.sort.csv"), Config())
    assert len(book["clusters"]) == 4  # type: ignore[arg-type]
    exp = load_expected(tmp_path / "recipes.expected.csv")
    rec = analyze_closed(load_sort(tmp_path / "recipes.sort.csv", exp), exp)
    assert 0.7 <= rec["overall"]["rate"] <= 0.9  # type: ignore[index]
    assert any(c["flagged"] for c in rec["cards"])  # type: ignore[attr-defined]
    assert sum(1 for c in rec["cards"] if c["rate"] >= 0.9) >= 3  # type: ignore[attr-defined]


def test_deterministic_reports() -> None:
    study = load_sort(FX / "sort.csv")
    from card_sort_lab.report import render
    a = render.open_md(analyze(study, Config()), "sort.csv")
    assert a == render.open_md(analyze(study, Config()), "sort.csv")
    assert "\r" not in a
