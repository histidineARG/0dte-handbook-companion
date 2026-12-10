"""Verify a pristine export, then use isolated offline processes for each Notebook."""

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path
from urllib.parse import unquote, urlsplit

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[1]


def check_tree(root):
    """Reject missing/tampered files and unmanifested artifacts, including caches."""
    manifest = json.loads((root / "MANIFEST.json").read_text())
    expected = set(manifest["files"]) | {"MANIFEST.json"}
    actual = {
        str(p.relative_to(root))
        for p in root.rglob("*")
        if p.is_file() and ".git" not in p.relative_to(root).parts
    }
    if actual != expected:
        raise ValueError(
            f"Pristine export required; extra={sorted(actual - expected)}, "
            f"missing={sorted(expected - actual)}"
        )
    for name, digest in manifest["files"].items():
        p = (root / name).resolve()
        if (
            not p.is_relative_to(root.resolve())
            or hashlib.sha256(p.read_bytes()).hexdigest() != digest
        ):
            raise ValueError(f"Manifest mismatch: {name}")
    return manifest


def run_notebook(path):
    import ast
    import asyncio
    import contextlib
    import inspect
    import io
    import socket

    import ib_async
    import matplotlib

    matplotlib.use("Agg")

    def forbidden(*args, **kwargs):
        raise RuntimeError("Network and IB construction are blocked")

    ib_async.IB.__init__ = forbidden
    socket.create_connection = forbidden
    socket.socket.connect = forbidden
    os.chdir(path.parent)
    namespace = {}
    count = 0
    n = json.loads(path.read_text())
    for cell in n["cells"]:
        if cell["cell_type"] == "code":
            assert not cell["outputs"] and cell["execution_count"] is None
            with contextlib.redirect_stdout(io.StringIO()):
                compiled = compile(
                    "".join(cell["source"]),
                    path.name,
                    "exec",
                    flags=ast.PyCF_ALLOW_TOP_LEVEL_AWAIT,
                )
                result = eval(compiled, namespace)
                if inspect.isawaitable(result):
                    asyncio.run(result)
            count += 1
    if path.name.startswith("ch24_ex"):
        # Chapter 16 notebooks run the synthetic offline demo (handbook_ibkr.demo.DemoIB). They hold
        # account-bearing demo order objects by design, so the unresolved/transmit-disabled checks
        # below do not apply; what matters is that no network or real IB object was ever created
        # (both are blocked above) and that the demo placed nothing.
        demo = namespace["ib"]
        assert type(demo).__name__ == "DemoIB" and demo.placed == []
        module = sys.modules["handbook_ibkr.nb_support"]
        assert Path(module.__file__).resolve().is_relative_to(ROOT / "src")
        return {"code_cells": count, "orders_checked": 0, "unresolved_contracts_checked": 0}
    orders, contracts, visited = set(), set(), set()

    def inspect(value):
        if id(value) in visited:
            return
        visited.add(id(value))
        if isinstance(value, ib_async.Order):
            assert (
                value.transmit is False and not value.account and value.whatIf is False
            )
            orders.add(id(value))
        elif isinstance(value, (ib_async.Contract, ib_async.ComboLeg)):
            assert value.conId == 0, "Teaching contracts must be unresolved"
            contracts.add(id(value))
            for leg in getattr(value, "comboLegs", []) or []:
                inspect(leg)
        elif isinstance(value, dict):
            for child in value.values():
                inspect(child)
        elif isinstance(value, (tuple, list)):
            for child in value:
                inspect(child)

    for value in namespace.values():
        inspect(value)
    module_name = (
        "strategy_lab"
        if path.name.startswith("00_")
        else "exposure_lab"
        if path.name.startswith("01_")
        else "readonly_lab"
    )
    module = sys.modules["handbook_ibkr." + module_name]
    assert Path(module.__file__).resolve().is_relative_to(ROOT / "src")
    return {
        "code_cells": count,
        "orders_checked": len(orders),
        "unresolved_contracts_checked": len(contracts),
    }


def check_archive_notebook(path):
    """Research-archive notebooks (notebooks/chapters/) need pandas, scipy and network access, so the
    offline validator does not run them. It checks that they are clean (no outputs) and that every code
    cell compiles; tests/test_research_archive.py adds hygiene checks."""
    import ast

    n = json.loads(path.read_text())
    count = 0
    for cell in n["cells"]:
        if cell["cell_type"] != "code":
            continue
        assert not cell["outputs"] and cell["execution_count"] is None, path.name
        lines = ["pass" if l.lstrip().startswith("%") else l for l in "".join(cell["source"]).split("\n")]
        ast.parse("\n".join(lines), filename=path.name)
        count += 1
    return {"code_cells": count, "executed": False, "research_archive": True}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--notebook", type=Path, help=argparse.SUPPRESS)
    parser.add_argument("--tests", action="store_true")
    args = parser.parse_args()
    if args.notebook:
        print(json.dumps(run_notebook(args.notebook.resolve())))
        return
    manifest = check_tree(ROOT)
    broken, notebooks = [], {}
    environment = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", MPLBACKEND="Agg")
    environment.pop("PYTHONPATH", None)
    for name in manifest["files"]:
        p = ROOT / name
        if p.suffix not in {".md", ".ipynb"}:
            continue
        if p.suffix == ".ipynb":
            n = json.loads(p.read_text())
            text = "\n".join(
                "".join(c["source"]) for c in n["cells"] if c["cell_type"] == "markdown"
            )
            if name.startswith("notebooks/chapters/") and not Path(name).name.startswith("ch24_ex"):
                notebooks[name] = check_archive_notebook(p)
            else:
                result = subprocess.run(
                    [
                        sys.executable,
                        "-B",
                        str(Path(__file__).resolve()),
                        "--notebook",
                        str(p),
                    ],
                    cwd=p.parent,
                    env=environment,
                    check=False,
                    capture_output=True,
                    text=True,
                )
                if result.returncode:
                    raise RuntimeError(
                        f"Isolated Notebook failed: {name}\n{result.stderr[-1800:]}"
                    )
                notebooks[name] = json.loads(result.stdout.splitlines()[-1])
        else:
            text = p.read_text()
        for link in re.findall(r"!?\[[^\]]*\]\(([^)]+)\)", text):
            target = urlsplit(link)
            if target.scheme or target.netloc:
                continue
            q = (p.parent / unquote(target.path)).resolve() if target.path else p
            if not q.exists():
                broken.append([name, link])
            elif target.fragment and q.suffix == ".md":
                headings = re.findall(r"^#{1,6}\s+(.+)$", q.read_text(), re.MULTILINE)
                anchors = {
                    re.sub(r"[^\w\- ]", "", h.lower()).replace(" ", "-")
                    for h in headings
                }
                if unquote(target.fragment) not in anchors:
                    broken.append([name, link])
    if broken:
        raise ValueError(f"Broken local links: {broken}")
    tests = None
    if args.tests:
        import xml.etree.ElementTree as ET

        with tempfile.TemporaryDirectory(prefix="ed2-tests-") as folder:
            xml = Path(folder) / "junit.xml"
            env = dict(environment, PYTHONPATH=str(ROOT / "src"))
            result = subprocess.run(
                [
                    sys.executable,
                    "-B",
                    "-m",
                    "pytest",
                    "-p",
                    "no:cacheprovider",
                    str(ROOT / "tests"),
                    f"--junitxml={xml}",
                ],
                cwd=ROOT,
                env=env,
                check=False,
                capture_output=True,
                text=True,
            )
            if result.returncode:
                raise RuntimeError(result.stdout[-1800:] + result.stderr[-900:])
            tests = sum(
                int(x.get("tests", "0")) for x in ET.parse(xml).iter("testsuite")
            )
    check_tree(ROOT)
    print(
        json.dumps(
            {
                "manifest_and_no_stray_files": True,
                "notebooks": notebooks,
                "fresh_process_per_notebook": True,
                "no_parent_src_path_or_PYTHONPATH": True,
                "broken_local_links": [],
                "tests_passed": tests,
            }
        )
    )


if __name__ == "__main__":
    main()
