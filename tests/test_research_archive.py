"""Offline checks for the research archive (figures/ and notebooks/chapters/): no downloads, no network."""

import ast
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "figures" / "scripts"
CHAPTERS = ROOT / "notebooks" / "chapters"
DATA = ROOT / "figures" / "data" / "public"
DOC = ROOT / "docs" / "RESEARCH_ARCHIVE.md"

# Terms that must never appear in these folders (split so this file does not match itself).
PRIVATE = [
    "option" + "db", "light" + "box", "author's option", "author's data" + "base", "mys" + "ql", "metal" + "box",
    "/Us" + "ers/", "/ho" + "me/", "/work" + "space", "bright" + "inside", "git-" + "ignored, never committed",
    "ed" + "2/", "BI" + "LL:", "Claims(", "claims.add", "ib" + "kr/", "HANDBOOK_" + "LIGHT",
]
MODULES = {"common", "book", "public_equity", "model_options", "own_chains", "covered_call_compare"}
# Chapter notebooks the manuscript cites by exact name (old numbering).
CITED_NOTEBOOKS = [
    "ch01_introduction", "ch02_performance_metrics", "ch03_investment_strategies", "ch04_option_trading_basics",
    "ch05_spy_past_30_years", "ch06_return_boosters", "ch07_0dte_roi_booster", "ch11_how_the_0dte_market_changed",
    "ch19_stress_test_aug_5_2024", "ch20_did_0dte_make_markets_fragile", "ch21_bull_regime_bias_0dte_win_rates",
    "ch22_presidential_statements_gaps_swings", "ch23_mag7_concentration_beta_strikes",
]
CITED_SCRIPTS = ["fig4-09_spx_0dte_volume_cboe", "fig6-08_daily_covered_call_model", "fig6-09_0dte_1dte_comparison",
                 "model_options", "public_equity"]


def archive_files():
    for folder in (ROOT / "figures", CHAPTERS):
        for p in folder.rglob("*"):
            skip = {"__pycache__", "cache", "out", "own"} & set(p.relative_to(ROOT).parts)
            if p.is_file() and not skip and p.suffix in {".py", ".ipynb", ".csv", ".md", ".txt"}:
                yield p
    yield DOC


def notebooks():
    """The archived research notebooks; the two Chapter 16 example notebooks (ch24_ex*) in the same folder
    are executed offline by the validator and covered by tests/test_ch24_notebooks.py."""
    return sorted(p for p in CHAPTERS.glob("ch*.ipynb") if not p.name.startswith("ch24_ex"))


def test_all_scripts_parse():
    files = sorted(SCRIPTS.glob("*.py"))
    assert len(files) >= 80
    for p in files:
        compile(p.read_text(), str(p), "exec")


def test_local_imports_resolve_and_no_ib_or_network_clients():
    for p in SCRIPTS.glob("*.py"):
        tree = ast.parse(p.read_text())
        for node in ast.walk(tree):
            names = []
            if isinstance(node, ast.Import):
                names = [a.name.split(".")[0] for a in node.names]
            elif isinstance(node, ast.ImportFrom) and node.module and node.level == 0:
                names = [node.module.split(".")[0]]
            for n in names:
                local = (SCRIPTS / f"{n}.py").exists()
                if n in MODULES or local:
                    assert (SCRIPTS / f"{n}.py").exists(), (p.name, n)
                assert n not in {"ib_async", "ib_" + "insync", "ibapi", "handbook_ibkr", "socket", "subprocess"}, (p.name, n)


def test_cited_files_exist():
    for stem in CITED_SCRIPTS:
        assert (SCRIPTS / f"{stem}.py").is_file(), stem
    for stem in CITED_NOTEBOOKS:
        assert (CHAPTERS / f"{stem}.ipynb").is_file(), stem
    assert (DATA / "presidential_events.csv").is_file() and (DATA / "cboe_spx_0dte_volume.csv").is_file()
    assert len(notebooks()) == 20


def test_notebooks_are_clean_and_compile():
    for nb in notebooks():
        data = json.loads(nb.read_text())
        assert data["nbformat"] == 4
        for cell in data["cells"]:
            if cell["cell_type"] == "code":
                assert cell["outputs"] == [] and cell["execution_count"] is None, nb.name
                ast.parse("\n".join(
                    "pass" if l.lstrip().startswith("%") else l for l in "".join(cell["source"]).split("\n")))


def test_notebook_references_resolve():
    for nb in notebooks():
        data = json.loads(nb.read_text())
        code = "\n".join("".join(c["source"]) for c in data["cells"] if c["cell_type"] == "code")
        text = "\n".join("".join(c["source"]) for c in data["cells"] if c["cell_type"] == "markdown")
        for stem in re.findall(r'figure\("([^"]+)"\)', code):
            assert (SCRIPTS / f"{stem}.py").is_file(), (nb.name, stem)
        for rel in re.findall(r"\]\((\.\./\.\./[^)#]+)\)", text):
            assert (nb.parent / rel).resolve().exists(), (nb.name, rel)
        assert "claims" not in code, nb.name


def test_own_data_scripts_are_documented_and_have_model_versions():
    own = sorted(p.stem for p in SCRIPTS.glob("fig*.py") if "own_chains" in p.read_text())
    assert len(own) == 9
    doc = DOC.read_text()
    for stem in own:
        assert (SCRIPTS / f"{stem}_model.py").is_file(), stem
        assert f"`{stem}.py` | needs your own data" in doc, stem
    assert "requires your own data" in (SCRIPTS / "own_chains.py").read_text()


def test_every_archive_file_is_listed_in_the_doc():
    doc = DOC.read_text()
    for p in list(SCRIPTS.glob("fig*.py")) + notebooks():
        assert f"`{p.name}`" in doc, p.name
    for name in sorted(MODULES) + [p.name for p in DATA.glob("*.csv")]:
        assert name in doc, name


def test_no_private_strings_or_paths_in_archive():
    problems = []
    for p in archive_files():
        text = p.read_text(errors="replace")
        for term in PRIVATE:
            if term.lower() in text.lower():
                problems.append((str(p.relative_to(ROOT)), term))
    assert problems == []


def test_public_csvs_hold_no_account_or_credential_fields():
    for p in DATA.glob("*.csv"):
        assert b"\r" not in p.read_bytes(), p.name  # LF only, so the manifest hash matches the committed blob
        header = p.read_text().split("\n", 1)[0].lower()
        for bad in ("account", "password", "token", "key", "secret", "position"):
            assert bad not in header.replace("source_url", ""), (p.name, bad)


def test_own_chains_raises_clear_error_without_files(tmp_path):
    pytest.importorskip("pandas")
    pytest.importorskip("matplotlib")
    pytest.importorskip("scipy")
    work = tmp_path / "figures"
    shutil.copytree(ROOT / "figures", work, ignore=shutil.ignore_patterns("__pycache__", "cache", "out", "own"))
    code = (
        "import sys; sys.path.insert(0, 'scripts')\n"
        "import own_chains as L\n"
        "assert L.available('short_premium_daily.csv') is False\n"
        "try:\n    L.read('short_premium_daily.csv')\nexcept L.MissingOwnData as e:\n    print('ok', 'own end-of-day' in str(e))\n"
    )
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", MPLBACKEND="Agg")
    env.pop("HANDBOOK_OWN_DATA_DIR", None)
    out = subprocess.run([sys.executable, "-B", "-c", code], cwd=work, env=env, capture_output=True, text=True)
    assert out.returncode == 0, out.stderr[-800:]
    assert "ok True" in out.stdout


def test_fig4_09_renders_offline_from_committed_csv(tmp_path):
    for mod in ("pandas", "matplotlib", "scipy"):
        pytest.importorskip(mod)
    work = tmp_path / "figures"
    shutil.copytree(ROOT / "figures", work, ignore=shutil.ignore_patterns("__pycache__", "cache", "out", "own"))
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", MPLBACKEND="Agg")

    runner = (
        "import socket, runpy\n"
        "def f(*a, **k):\n    raise RuntimeError('network blocked')\n"
        "socket.create_connection = f\nsocket.socket.connect = f\n"
        "runpy.run_path('scripts/fig4-09_spx_0dte_volume_cboe.py', run_name='__main__')\n"
    )
    out = subprocess.run([sys.executable, "-B", "-c", runner], cwd=work,
                         env=dict(env, PYTHONPATH=str(work / "scripts")), capture_output=True, text=True)
    assert out.returncode == 0, out.stderr[-800:]
    assert (work / "out" / "fig4-09_spx_0dte_volume_cboe.png").stat().st_size > 5000
