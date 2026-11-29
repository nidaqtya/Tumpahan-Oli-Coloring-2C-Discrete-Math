import importlib
from pathlib import Path

from algorithms.registry import AlgorithmRegistry

# Memuat otomatis semua modul di algorithms/ termasuk subfolder algorithms/coloring/
_pkg_dir = Path(__file__).resolve().parent
for _py_file in sorted(_pkg_dir.rglob("*.py")):
    if _py_file.name.startswith("_") or _py_file.name == "registry.py":
        continue
    _rel_parts = _py_file.relative_to(_pkg_dir).with_suffix("").parts
    _module_name = ".".join([__name__, *_rel_parts])
    importlib.import_module(_module_name)

__all__ = ["AlgorithmRegistry"]
