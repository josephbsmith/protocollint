#!/usr/bin/env python3
import argparse
import html
import json
from pathlib import Path


REQUIRED = {
    "title": None, "question": None,
    "outcome": ("name", "unit", "measurement_schedule"),
    "baseline": ("duration", "procedure"),
    "intervention": ("conditions", "schedule"),
    "randomization": ("used", "method", "sequence_generated_before_start"),
    "washout": ("used", "rationale"),
    "missing_data_plan": None, "stopping_rule": None, "confounders": None, "analysis_plan": None,
}


def load(path):
    path = Path(path)
    if path.suffix.lower() == ".json":
        data = json.loads(path.read_text())
    else:
        try:
            import yaml
        except ImportError as exc:
            raise SystemExit(
                "PyYAML is required for YAML input: python3 -m pip install -r requirements.txt"
            ) from exc
        data = yaml.safe_load(path.read_text())
    if not isinstance(data, dict):
        raise ValueError("protocol root must be a mapping")
    return data


def lint(data):
    errors, warnings = [], []
    for field, children in REQUIRED.items():
        value = data.get(field)
        if value is None or value == "":
            errors.append(f"{field}: required decision is missing")
            continue
        if children:
            if not isinstance(value, dict):
                errors.append(f"{field}: must be a mapping")
                continue
            for child in children:
                if child not in value or value[child] in (None, ""):
                    errors.append(f"{field}.{child}: required decision is missing")
    outcome = data.get("outcome", {})
    if isinstance(outcome, dict) and outcome.get("unit", "").lower() in {"better", "worse", "improved"}:
        errors.append("outcome.unit: use a measurable unit, not a direction of change")
    conditions = data.get("intervention", {}).get("conditions", []) if isinstance(data.get("intervention"), dict) else []
    randomization = data.get("randomization", {}) if isinstance(data.get("randomization"), dict) else {}
    if len(conditions) > 1 and not randomization.get("used"):
        warnings.append("randomization.used: multiple conditions are not randomized; document the resulting limitation")
    if randomization.get("used") and not randomization.get("sequence_generated_before_start"):
        errors.append("randomization.sequence_generated_before_start: randomized sequence must be fixed before collection")
    washout = data.get("washout", {}) if isinstance(data.get("washout"), dict) else {}
    if washout.get("rationale") and len(str(washout["rationale"]).split()) < 4:
        warnings.append("washout.rationale: rationale is too brief to review carryover risk")
    if isinstance(data.get("confounders"), list) and not data["confounders"]:
        warnings.append("confounders: none declared; confirm that this is intentional")
    return errors, warnings


def flatten(value, prefix=""):
    rows = []
    if isinstance(value, dict):
        for key, child in value.items():
            rows.extend(flatten(child, f"{prefix}.{key}" if prefix else key))
    elif isinstance(value, list):
        rows.append((prefix, "; ".join(map(str, value))))
    else:
        rows.append((prefix, str(value)))
    return rows


def render(data, errors, warnings):
    rows = "".join(f"<tr><th>{html.escape(key)}</th><td>{html.escape(value)}</td></tr>" for key, value in flatten(data))
    def issues(title, values):
        return f"<h2>{title}</h2><ul>{''.join(f'<li>{html.escape(v)}</li>' for v in values) or '<li>None</li>'}</ul>"
    return f"""<!doctype html><meta charset="utf-8"><title>{html.escape(str(data.get('title', 'Protocol')))}</title>
<style>body{{font:15px system-ui;max-width:850px;margin:2rem auto}}table{{border-collapse:collapse;width:100%}}th,td{{border:1px solid #aaa;padding:.45rem;text-align:left}}th{{width:32%}}@media print{{body{{margin:.5in}}}}</style>
<h1>{html.escape(str(data.get('title', 'Untitled protocol')))}</h1><p><b>Preregistered protocol review.</b> Generated before data collection; not medical advice.</p>
{issues('Errors', errors)}{issues('Warnings', warnings)}<h2>Declared protocol</h2><table>{rows}</table>"""


def main():
    parser = argparse.ArgumentParser(description="Lint an N-of-1 protocol before data collection")
    parser.add_argument("protocol"); parser.add_argument("--out", default="preregistration.html")
    args = parser.parse_args()
    data = load(args.protocol); errors, warnings = lint(data)
    Path(args.out).write_text(render(data, errors, warnings))
    print(f"{len(errors)} error(s), {len(warnings)} warning(s); wrote {args.out}")
    raise SystemExit(1 if errors else 0)


if __name__ == "__main__":
    main()
