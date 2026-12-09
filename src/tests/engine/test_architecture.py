"""Arxitektura qoidalari — hujjatda emas, testda.

engine/ paketlari pipeline tartibida qatlamlangan va bog'liqlik faqat bir tomonga:

    text  <-  ingestion
    text  <-  retrieval
              ranking          (engine ichida hech narsaga bog'liq emas)
    *     <-  search           (orkestrator, hammasini yig'adi)

Va eng muhimi: engine Django'ni, apps/ ni yoki evaluation/ ni HECH QACHON import qilmaydi.
Kimdir tasodifan qoidani buzsa, bu test yiqiladi.
"""

import ast
from pathlib import Path

import pytest

ENGINE = Path(__file__).resolve().parents[2] / "engine"

FORBIDDEN_EVERYWHERE = ("django", "apps", "config", "evaluation", "tests")

# Har bir paket engine ichidan qaysi paketlarni import qilishi MUMKIN
ALLOWED = {
    "text": {"text"},
    "ingestion": {"ingestion", "text", "schemas"},
    "retrieval": {"retrieval", "text"},
    "ranking": {"ranking"},
    "search": {"search", "text", "ingestion", "retrieval", "ranking", "schemas"},
}


def imported_modules(path: Path) -> set[str]:
    tree = ast.parse(path.read_text(encoding="utf-8"))
    found: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            found |= {alias.name for alias in node.names}
        elif isinstance(node, ast.ImportFrom) and node.module and node.level == 0:
            found.add(node.module)
    return found


ENGINE_FILES = sorted(p for p in ENGINE.rglob("*.py"))


@pytest.mark.parametrize("path", ENGINE_FILES, ids=lambda p: str(p.relative_to(ENGINE)))
def test_engine_does_not_depend_on_django_or_project_layers(path):
    for module in imported_modules(path):
        assert module.split(".")[0] not in FORBIDDEN_EVERYWHERE, f"{path.name} -> {module}"


@pytest.mark.parametrize(
    "path",
    [p for p in ENGINE_FILES if p.parent.name in ALLOWED],
    ids=lambda p: str(p.relative_to(ENGINE)),
)
def test_engine_layers_depend_only_downwards(path):
    package = path.parent.name
    for module in imported_modules(path):
        parts = module.split(".")
        if parts[0] != "engine" or len(parts) < 2:
            continue
        assert parts[1] in ALLOWED[package], (
            f"engine/{package}/{path.name} -> {module}: "
            f"'{package}' faqat {sorted(ALLOWED[package])} ga bog'liq bo'lishi mumkin"
        )
