"""Simple text DB parser for ini-style game data files."""

from pathlib import Path


def _parse_value(raw: str):
    value = raw.strip()
    if value.isdigit() or (value.startswith("-") and value[1:].isdigit()):
        return int(value)
    if value.lower() in {"true", "false"}:
        return value.lower() == "true"
    return value


def parse_sections(text: str) -> tuple[dict[str, object], dict[str, list[dict[str, object]]]]:
    """Return root key-values and named sections (duplicate names become a list)."""
    root: dict[str, object] = {}
    sections: dict[str, list[dict[str, object]]] = {}
    current: str | None = None

    for line in text.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue

        if stripped.startswith("[") and stripped.endswith("]"):
            current = stripped[1:-1].strip()
            sections.setdefault(current, []).append({})
            continue

        if "=" not in stripped:
            continue

        key, value = stripped.split("=", 1)
        key = key.strip()
        parsed = _parse_value(value)

        if current is None:
            root[key] = parsed
        else:
            sections[current][-1][key] = parsed

    return root, sections


def load_text_db(path: Path) -> tuple[dict[str, object], dict[str, list[dict[str, object]]]]:
    return parse_sections(path.read_text(encoding="utf-8"))
