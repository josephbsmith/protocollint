#!/usr/bin/env python3
import sys
from pathlib import Path
from protocollint import lint, load, render

data = load(Path(__file__).with_name("example.yaml"))
errors, warnings = lint(data)
assert errors == []
assert "Declared protocol" in render(data, errors, warnings)
broken = dict(data)
broken["missing_data_plan"] = ""
broken["randomization"] = {"used": True, "method": "coin", "sequence_generated_before_start": False}
errors, _ = lint(broken)
assert any("missing_data_plan" in error for error in errors)
assert any("sequence_generated_before_start" in error for error in errors)

# JSON input must work even with PyYAML unimportable (sys.modules trick blocks the import).
had_yaml = sys.modules.pop("yaml", None)
sys.modules["yaml"] = None
try:
    json_data = load(Path(__file__).with_name("demo") / "example.json")
    json_errors, json_warnings = lint(json_data)
    assert json_errors == []
    assert "Declared protocol" in render(json_data, json_errors, json_warnings)
finally:
    del sys.modules["yaml"]
    if had_yaml is not None:
        sys.modules["yaml"] = had_yaml

print("ProtocolLint check passed")
