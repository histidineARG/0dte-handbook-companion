"""The committed Chapter 16 notebooks match their generator and carry no outputs."""

import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("build_ch24", ROOT / "tools" / "build_ch24_notebooks.py")
build = importlib.util.module_from_spec(spec)
spec.loader.exec_module(build)


def test_generator_and_committed_notebooks_agree():
    for name, cells in build.NOTEBOOKS.items():
        committed = json.loads((ROOT / "notebooks" / "chapters" / f"{name}.ipynb").read_text())
        assert [(c["cell_type"], "".join(c["source"])) for c in committed["cells"]] == [
            (c["cell_type"], c["source"]) for c in cells
        ]


def test_no_outputs_and_offline_defaults():
    for name in build.NOTEBOOKS:
        nb = json.loads((ROOT / "notebooks" / "chapters" / f"{name}.ipynb").read_text())
        code = [c for c in nb["cells"] if c["cell_type"] == "code"]
        assert all(c["outputs"] == [] and c["execution_count"] is None for c in code)
        source = "\n".join("".join(c["source"]) for c in code)
        assert "ALLOW_PAPER_CONNECTION = False" in source
    ex2 = (ROOT / "notebooks" / "chapters" / "ch24_ex2_paper_iron_condor.ipynb").read_text()
    assert "DRY_RUN = True" in ex2 and "authorize_send" in ex2 and "permit=permit" in ex2
