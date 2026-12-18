import builtins
import json
from pathlib import Path
from typing import Any

import pytest

from galaxy.tool_util.provided_metadata import (
    LegacyToolProvidedMetadata,
    parse_tool_provided_metadata,
    ToolProvidedMetadata,
)


def _force_ascii_default_open(monkeypatch: pytest.MonkeyPatch) -> list[str | None]:
    real_open = builtins.open
    encodings: list[str | None] = []

    def ascii_default_open(file: Any, mode: str = "r", *args: Any, **kwargs: Any) -> Any:
        if "b" not in mode:
            encodings.append(kwargs.get("encoding"))
            if "encoding" not in kwargs and len(args) < 2:
                kwargs["encoding"] = "ascii"
        return real_open(file, mode, *args, **kwargs)

    monkeypatch.setattr(builtins, "open", ascii_default_open)
    return encodings


def test_tool_provided_metadata_utf8_roundtrip(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    meta_file = tmp_path / "galaxy.json"
    payload = {"out": {"name": "café µm", "ext": "txt"}}
    meta_file.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")

    encodings = _force_ascii_default_open(monkeypatch)
    parsed = parse_tool_provided_metadata(str(meta_file))
    assert isinstance(parsed, ToolProvidedMetadata)
    assert parsed.get_dataset_meta("out", 1, "uuid-1") == payload["out"]
    parsed.rewrite()

    assert encodings == ["utf-8", "utf-8", "utf-8"]
    assert json.loads(meta_file.read_text(encoding="utf-8")) == payload


def test_legacy_tool_provided_metadata_utf8_roundtrip(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    meta_file = tmp_path / "galaxy.json"
    entry = {"type": "dataset", "dataset_id": 1, "name": "α-helix naïve"}
    meta_file.write_text(json.dumps(entry, ensure_ascii=False) + "\n", encoding="utf-8")

    encodings = _force_ascii_default_open(monkeypatch)
    parsed = parse_tool_provided_metadata(str(meta_file))
    assert isinstance(parsed, LegacyToolProvidedMetadata)
    assert parsed.get_dataset_meta("out", 1, "uuid-1") == entry
    parsed.rewrite()

    assert encodings == ["utf-8", "utf-8", "utf-8"]
    assert json.loads(meta_file.read_text(encoding="utf-8").strip()) == entry
