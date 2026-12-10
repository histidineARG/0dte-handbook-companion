"""Offline checks for the data package (figures/data_package/), the 2026-edition diagram scripts and the covered-call
comparison model. Nothing here downloads data: price files are synthetic and sockets are blocked in every subprocess."""

import ast
import json
import math
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = ROOT / "figures" / "data_package"
SCRIPTS = ROOT / "figures" / "scripts"
PUBLIC = ROOT / "figures" / "data" / "public"

PACKAGE_STEMS = ["01_download", "02_ch5_stats", "03_vrp", "04_structures_kelly", "04b_sensitivity", "05_charts",
                 "06_worked_examples", "07_beta_table", "08_spy_metrics"]
NETWORK_STEMS = {"01_download", "07_beta_table"}
OFFLINE_RUN_ORDER = ["02_ch5_stats", "03_vrp", "04_structures_kelly", "04b_sensitivity", "05_charts",
                     "06_worked_examples", "08_spy_metrics"]
DIAGRAMS = [
    "fig14-01_teaching_architecture", "fig14-02_validation_stages", "fig15-01_paper_architecture",
    "fig15-06_offline_condor_preview", "fig15-a_readonly_network", "fig16-01_paper_confirmation",
    "fig16-b_synthetic_readonly", "fig16-c_synthetic_stock_preview", "fig17-01_guardrail_layers",
    "fig18-01_teaching_day", "fig18-02_synthetic_dashboard", "fig7-02_fly_vs_condor_payoff_book",
]
# Strings that must not appear in these files (split so this file does not match itself).
PRIVATE = ["option" + "db", "/Us" + "ers/", "/ho" + "me/", "/tm" + "p/", "/work" + "space", "ed" + "2/", "ib_" + "insync",
           "ibkr" + "/", "bright" + "inside", "metal" + "box"]
NO_NETWORK_RUNNER = (
    "import socket, runpy, sys, os\n"
    "def blocked(*a, **k):\n    raise RuntimeError('network blocked')\n"
    "socket.create_connection = blocked\nsocket.socket.connect = blocked\n"
    "sys.path.insert(0, os.path.dirname(sys.argv[1]))\n"
    "runpy.run_path(sys.argv[1], run_name='__main__')\n"
)


def _env():
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", MPLBACKEND="Agg")
    env.pop("PYTHONPATH", None)
    return env


def _run_blocked(script, cwd, extra_path=None):
    env = _env()
    if extra_path:
        env["PYTHONPATH"] = str(extra_path)
    return subprocess.run([sys.executable, "-B", "-c", NO_NETWORK_RUNNER, str(script)], cwd=cwd, env=env,
                          capture_output=True, text=True)


def _synthetic_prices(folder):
    """Random-walk price and volatility files in the formats the downloader writes (no real data)."""
    import numpy as np
    import pandas as pd

    folder.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(7)
    idx = pd.bdate_range("1990-01-02", "2026-10-30")

    def ohlc(start, p0):
        close = p0 * np.exp(np.cumsum(rng.normal(0.0003, 0.011, len(idx))))
        op = close * np.exp(rng.normal(0, 0.003, len(idx)))
        df = pd.DataFrame({"Open": op, "High": np.maximum(op, close) * 1.004, "Low": np.minimum(op, close) * 0.996,
                           "Close": close, "Adj Close": close * 0.97, "Volume": 1e6, "Dividends": 0.0,
                           "Stock Splits": 0.0}, index=idx)
        df.index.name = "Date"
        return df.loc[start:]

    ohlc("1993-01-29", 40).to_csv(folder / "SPY_daily.csv")
    ohlc("1999-03-10", 40).to_csv(folder / "QQQ_daily.csv")
    ohlc("1990-01-02", 350).to_csv(folder / "GSPC_daily.csv")
    for sym, start in (("VIX", "1990-01-02"), ("VIX9D", "2011-01-01"), ("VIX1D", "2022-04-01")):
        i = idx[idx >= start]
        c = 12 + 8 * np.abs(rng.standard_normal(len(i)))
        pd.DataFrame({"DATE": i.strftime("%m/%d/%Y"), "OPEN": c * 1.01, "HIGH": c * 1.05, "LOW": c * 0.95,
                      "CLOSE": c}).to_csv(folder / f"{sym}_History.csv", index=False)


# ---------------------------------------------------------------------------------------------- data package

def test_data_package_files_exist_parse_and_are_clean():
    for stem in PACKAGE_STEMS:
        p = PACKAGE / "scripts" / f"{stem}.py"
        assert p.is_file(), stem
        text = p.read_text()
        ast.parse(text)
        imported = {a.name.split(".")[0] for n in ast.walk(ast.parse(text)) if isinstance(n, ast.Import) for a in n.names}
        imported |= {n.module.split(".")[0] for n in ast.walk(ast.parse(text)) if isinstance(n, ast.ImportFrom) and n.module}
        assert ("yfinance" in imported or "urllib" in imported) == (stem in NETWORK_STEMS), stem
    for p in list((PACKAGE / "scripts").glob("*.py")) + [PACKAGE / "README.md"]:
        text = p.read_text()
        for term in PRIVATE:
            assert term not in text.lower(), (p.name, term)
        assert "\r" not in text
    assert not (PACKAGE / "scripts" / "09_build_docx.py").exists()


def test_data_package_readme_and_archive_doc_list_every_script():
    readme = (PACKAGE / "README.md").read_text()
    doc = (ROOT / "docs" / "RESEARCH_ARCHIVE.md").read_text()
    for stem in PACKAGE_STEMS:
        assert f"`{stem}.py`" in readme, stem
    assert "figures/data_package/README.md" in doc


@pytest.mark.parametrize("module", ["pandas", "numpy", "scipy", "matplotlib"])
def test_data_package_dependencies_are_declared(module):
    reqs = (ROOT / "requirements-tested.txt").read_text() + (ROOT / "requirements-research.txt").read_text()
    assert module in reqs.lower()


def test_data_package_runs_offline_on_synthetic_prices(tmp_path):
    for mod in ("pandas", "numpy", "scipy", "matplotlib"):
        pytest.importorskip(mod)
    work = tmp_path / "figures"
    shutil.copytree(PACKAGE, work / "data_package", ignore=shutil.ignore_patterns("__pycache__"))
    _synthetic_prices(work / "data" / "cache" / "data_package")
    for stem in OFFLINE_RUN_ORDER:
        out = _run_blocked(work / "data_package" / "scripts" / f"{stem}.py", tmp_path)
        assert out.returncode == 0, (stem, out.stderr[-900:])
    results = work / "out" / "data_package" / "results"
    for name in ("ch5_stats.json", "vrp_stats.json", "structures_kelly.json", "sensitivity.json", "spy_metrics.json",
                 "worked_examples.json", "spx_vol_panel.csv", "ch5_yearly.csv"):
        assert (results / name).stat().st_size > 100, name
    assert len(list((work / "out" / "data_package" / "charts").glob("*.png"))) == 10
    kelly = json.loads((results / "structures_kelly.json").read_text())
    fly = kelly["IronFly_wings_1.5sd"]
    assert fly["n_days"] > 500 and 0 <= fly["empirical_win_rate"] <= 100
    assert math.isfinite(fly["kelly_fraction_of_bankroll_at_max_risk"])
    assert kelly["_assumptions"]["pricing"].startswith("Black-Scholes")
    assert not (ROOT / "figures" / "out" / "data_package").exists()      # nothing was written into the repository


def test_data_package_keeps_every_output_under_figures_out_and_cache():
    text = (PACKAGE / "scripts" / "pipeline_common.py").read_text()
    assert '"data" / "cache" / "data_package"' in text and '"out" / "data_package"' in text
    for stem in PACKAGE_STEMS:
        assert "parents[1]" not in (PACKAGE / "scripts" / f"{stem}.py").read_text(), stem


# ---------------------------------------------------------------------------------------------- diagrams

def test_diagram_scripts_import_only_plotting_libraries():
    allowed = {"pathlib", "json", "textwrap", "math", "matplotlib", "numpy"}
    for stem in DIAGRAMS:
        tree = ast.parse((SCRIPTS / f"{stem}.py").read_text())
        for node in ast.walk(tree):
            names = []
            if isinstance(node, ast.Import):
                names = [a.name.split(".")[0] for a in node.names]
            elif isinstance(node, ast.ImportFrom) and node.module:
                names = [node.module.split(".")[0]]
            assert set(names) <= allowed, (stem, names)


def test_diagram_scripts_render_offline(tmp_path):
    for mod in ("matplotlib", "numpy"):
        pytest.importorskip(mod)
    work = tmp_path / "figures"
    shutil.copytree(ROOT / "figures", work, ignore=shutil.ignore_patterns("__pycache__", "cache", "out", "own"))
    for stem in DIAGRAMS:
        out = _run_blocked(work / "scripts" / f"{stem}.py", tmp_path)
        assert out.returncode == 0, (stem, out.stderr[-700:])
        png = work / "out" / f"{stem}.png"
        assert png.stat().st_size > 8000 and png.read_bytes()[:8] == b"\x89PNG\r\n\x1a\n", stem
    for stem in DIAGRAMS:
        if stem not in ("fig15-06_offline_condor_preview", "fig15-a_readonly_network"):
            assert (work / "out" / f"{stem}.svg").stat().st_size > 1000, stem
    values = json.loads((work / "out" / "fig18-02_synthetic_dashboard_values.json").read_text())
    assert values["synthetic"] is True and values["connected"] is False
    assert values["open_defined_expiry_risk"] + values["working_order_risk"] == 4000


def test_condor_inputs_are_synthetic_and_carry_no_account_data():
    data = json.loads((PUBLIC / "fig15-06_condor_inputs.json").read_text())
    assert set(data) == {"note", "payoff"}
    payoff = data["payoff"]
    assert payoff["synthetic"] is True
    assert not re.search(r"account|password|token|secret", json.dumps(data), re.I)

    def pnl(s):
        return sum(l["qty"] * l["multiplier"] * ((max(s - l["strike"], 0) if l["kind"] == "C" else max(l["strike"] - s, 0)) - l["entry"])
                   for l in payoff["legs"])

    assert [pnl(s) for s in (80, 93, 100, 107, 120)] == [-300, 0, 200, 0, -300]
    assert payoff["max_profit_usd"] == 200 and payoff["max_loss_usd"] == 300 and payoff["breakevens"] == [93, 107]


def test_book_variants_use_the_same_model_as_the_first_versions():
    book68 = (SCRIPTS / "fig6-08_daily_covered_call_model_book.py").read_text()
    first68 = (SCRIPTS / "fig6-08_daily_covered_call_model.py").read_text()
    for token in ("np.floor(S) + 1", "0 < intr < 3", "np.sqrt(1 / 252)"):
        assert token in book68 and token in first68, token
    assert "rcdefaults" in book68 and "rcdefaults" in (SCRIPTS / "fig6-09_0dte_1dte_comparison.py").read_text()


# ---------------------------------------------------------------------------------------------- covered-call model

@pytest.fixture(scope="module")
def ccc():
    sys.path.insert(0, str(SCRIPTS))
    try:
        import covered_call_compare
        yield covered_call_compare
    finally:
        sys.path.remove(str(SCRIPTS))
        sys.modules.pop("covered_call_compare", None)


def _rows(n=260, seed=11):
    import random
    rnd = random.Random(seed)
    rows, close = [], 400.0
    for i in range(n):
        opn = close * (1 + rnd.gauss(0, 0.004))
        close = opn * (1 + rnd.gauss(0.0004, 0.008))
        day = f"2023-{1 + i // 22:02d}-{1 + i % 22:02d}" if i < 22 * 12 else f"2024-{1 + (i - 264) // 22:02d}-{1 + (i - 264) % 22:02d}"
        rows.append({"date": day, "open": opn, "close": close, "vix1d_close": 10 + 20 * rnd.random()})
    return rows


def test_call_price_basics(ccc):
    assert ccc.call_price(105, 100, 0, 1 / 252) == 5
    assert ccc.call_price(100, 105, 0.2, 0) == 0
    assert 7.5 < ccc.call_price(100, 100, 0.2, 1.0) < 8.5        # about 0.4 * sigma * S for an at-the-money call
    with pytest.raises(ValueError):
        ccc.call_price(-1, 100, 0.2, 1)


def test_timing_accounting_and_friction(ccc):
    rows = _rows(120)
    for mode in ("0DTE", "1DTE"):
        curve, ledger = ccc.simulate(rows, mode, rows[-1]["date"])
        assert len(ledger) == len(curve) - 1
        assert all(x["vol_source_date"] < x["expiry_date"] for x in ledger)
        if mode == "0DTE":
            assert all(x["entry_date"] == x["expiry_date"] and x["entry_reference"] == "open" for x in ledger)
        else:
            assert all(x["entry_date"] < x["expiry_date"] and x["entry_reference"] == "close" for x in ledger)
        expected = curve[-1]["stock_close"] + sum(x["gross_premium"] - x["haircut"] - x["intrinsic_debit"] for x in ledger)
        assert math.isclose(curve[-1]["nav"], expected, abs_tol=1e-9)
        costly, _ = ccc.simulate(rows, mode, rows[-1]["date"], haircut=0.02)
        assert math.isclose(curve[-1]["nav"] - costly[-1]["nav"], len(ledger) * 0.02, abs_tol=1e-8)


def test_no_lookahead_in_prices(ccc):
    base = [dict(x) for x in _rows(8)]
    _, before = ccc.simulate(base, "0DTE", base[-1]["date"])
    changed = [dict(x) for x in base]
    changed[1]["vix1d_close"] *= 4                       # same-session VIX1D must not enter the first 0DTE price
    _, after = ccc.simulate(changed, "0DTE", changed[-1]["date"])
    assert before[0]["gross_premium"] == after[0]["gross_premium"]
    assert before[1]["gross_premium"] != after[1]["gross_premium"]
    changed = [dict(x) for x in base]
    changed[1]["close"] *= 1.2                           # the expiry close changes the payoff, never the premium
    _, after = ccc.simulate(changed, "0DTE", changed[-1]["date"])
    assert before[0]["gross_premium"] == after[0]["gross_premium"]
    assert before[0]["intrinsic_debit"] != after[0]["intrinsic_debit"]


def test_stock_only_mode_and_invalid_scenarios(ccc):
    rows = _rows(30)
    curve, ledger = ccc.simulate(rows, "SPY", rows[-1]["date"])
    assert ledger == [] and [c["nav"] for c in curve] == [r["close"] for r in rows]
    for bad in (dict(mode="X"), dict(mode="0DTE", vol_multiplier=0), dict(mode="0DTE", haircut=-1)):
        with pytest.raises(ValueError):
            ccc.simulate(rows, bad.pop("mode"), rows[-1]["date"], **bad)
    with pytest.raises(ValueError):
        ccc.simulate(rows, "0DTE", rows[0]["date"])


def test_1dte_matches_the_first_version_of_the_model(ccc):
    """Independent re-implementation of the rules in fig6-08_daily_covered_call_model.py (zero haircut)."""
    pytest.importorskip("scipy")
    from scipy.stats import norm
    rows = _rows(200)

    def bs(S, K, sT):
        d1 = (math.log(S / K) + 0.5 * sT ** 2) / sT
        return S * norm.cdf(d1) - K * norm.cdf(d1 - sT)

    cash, short, roll, K, eq = 0.0, None, False, None, []
    for i, r in enumerate(rows):
        S = r["close"]
        if short is not None:
            intr = max(S - short, 0.0)
            cash -= intr
            roll = 0 < intr < 3
            K, short = short, None
        p = 0.0
        if i < len(rows) - 1:
            k = K if roll else float(math.floor(S) + 1)
            p = max(bs(S, k, r["vix1d_close"] / 100 * math.sqrt(1 / 252)), 0.0)
            cash += p
            short = k
        eq.append(S + cash - p)
    curve, _ = ccc.simulate(rows, "1DTE", rows[-1]["date"])
    assert all(math.isclose(a, b["nav"], rel_tol=1e-9, abs_tol=1e-7) for a, b in zip(eq, curve))


def test_run_all_returns_every_scenario_and_metrics_are_finite(ccc, monkeypatch):
    rows = _rows(264 + 30)
    monkeypatch.setitem(ccc.RULES, "windows", {"first_edition": rows[150]["date"], "extended": rows[-1]["date"]})
    result, curves = ccc.run_all(rows)
    assert set(curves) == {"SPY", "0DTE_haircut_0.00", "0DTE_haircut_0.02", "1DTE_haircut_0.00", "1DTE_haircut_0.02"}
    assert len(result["sensitivity"]) == 2 * 3 * 2 * 2
    for window in result["windows"].values():
        for m in window.values():
            assert all(math.isfinite(v) for v in m.values())


def test_rows_from_frame_rejects_missing_inputs(ccc):
    pd = pytest.importorskip("pandas")
    frame = pd.DataFrame({"open": [1.0, 2.0], "close": [1.0, float("nan")], "vix1d_close": [20.0, 20.0]},
                         index=pd.to_datetime(["2023-01-03", "2023-01-04"]))
    with pytest.raises(ValueError):
        ccc.rows_from_frame(frame)
