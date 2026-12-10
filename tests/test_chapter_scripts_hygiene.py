"""Static checks over the shipped code and notebooks: no private terms, accounts, paths or live switches."""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCAN = ("src", "scripts", "notebooks", "tools", "examples", "docs", "tests", "figures")
TEXT = {".py", ".ipynb", ".md", ".example", ".json", ".csv", ".txt", ".toml"}
PRIVATE_TERMS = ["light" + "box", "option" + "db", "ib_" + "insync", "/Us" + "ers/", "/ho" + "me/", "bright" + "inside"]
ACCOUNT_CODE = re.compile(r"\b(?:DU|DF)(?=[A-Z0-9]*\d)[A-Z0-9]{3,}\b|\bU[A-Z]?\d{5,}\b")
ALLOWED_ACCOUNT_LITERALS = re.compile(r"^(DUTEST\d{3}|DFTEST\d{3}|DFOTHER\d{3}|DUOTHER\d{3}|DUSYNTH\d{2}|DU1234567|DF1234567|U1234567)$")


def files():
    for folder in SCAN:
        for p in (ROOT / folder).rglob("*"):
            if p.is_file() and (p.suffix in TEXT) and "__pycache__" not in p.parts:
                yield p


def test_no_private_terms_paths_or_real_looking_accounts():
    problems = []
    for p in files():
        text = p.read_text(errors="replace")
        for term in PRIVATE_TERMS:
            if term in text.lower():
                problems.append((str(p.relative_to(ROOT)), term))
        for m in ACCOUNT_CODE.finditer(text):
            if not ALLOWED_ACCOUNT_LITERALS.match(m.group(0)):
                problems.append((str(p.relative_to(ROOT)), "account-like"))
    assert problems == []


def test_chapter_scripts_use_ib_async_only_and_no_live_switches():
    for p in list((ROOT / "scripts").rglob("*.py")) + list((ROOT / "src").rglob("*.py")):
        text = p.read_text()
        assert "ib_async" in text or "insync" not in text
        assert not re.search(r"--live\b|allow_live|LIVE_OK|mode\s*=\s*['\"]live", text), p
        assert "7496" not in text and "4001" not in text, p  # IB's default live ports are never used


def test_cron_example_and_templates_carry_no_credentials():
    cron = (ROOT / "scripts/cron/crontab.example").read_text()
    assert "EXPECTED_PAPER_ACCOUNT" in cron and not ACCOUNT_CODE.search(cron)
    ini = (ROOT / "examples/setup/ibc-paper-readonly.ini.example").read_text()
    for line in ini.splitlines():
        if line.strip().lower().startswith(("ibloginid", "ibpassword")):
            assert line.split("=", 1)[1].strip() == "", line
