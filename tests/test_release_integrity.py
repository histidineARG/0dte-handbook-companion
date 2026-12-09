import hashlib
import importlib.util
import json
from pathlib import Path

import pytest

spec = importlib.util.spec_from_file_location(
    "release_validator", Path(__file__).parents[1] / "tools/validate_offline_release.py"
)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


def tree(tmp_path):
    (tmp_path / "data.txt").write_bytes(b"synthetic\n")
    (tmp_path / "MANIFEST.json").write_text(
        json.dumps({"files": {"data.txt": hashlib.sha256(b"synthetic\n").hexdigest()}})
    )
    return tmp_path


def test_pristine_tree_and_git_metadata(tmp_path):
    root = tree(tmp_path)
    (root / ".git").mkdir()
    (root / ".git/config").write_text("local test")
    module.check_tree(root)


def test_unmanifested_bytecode_is_rejected(tmp_path):
    root = tree(tmp_path)
    (root / "__pycache__").mkdir()
    (root / "__pycache__/private.pyc").write_bytes(b"unmanifested home-path artifact")
    with pytest.raises(ValueError, match="extra="):
        module.check_tree(root)


def test_changed_manifested_file_is_rejected(tmp_path):
    root = tree(tmp_path)
    (root / "data.txt").write_text("changed")
    with pytest.raises(ValueError, match="Manifest mismatch"):
        module.check_tree(root)
