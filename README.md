# ProtocolLint

ProtocolLint checks whether an N-of-1 protocol records its design decisions **before** data
collection and produces a printable preregistration. It does not recommend interventions or
interpret results medically.

```sh
python3 -m pip install -r requirements.txt
python3 protocollint.py example.yaml --out preregistration.html
```

The command exits nonzero when required decisions are missing. Warnings identify review questions
that do not necessarily make the protocol invalid. The portable contract is documented in
`protocol.schema.json`; `example.yaml` is a complete non-medical demonstration. JSON
protocols (`.json`) load natively; PyYAML from `requirements.txt` is only needed for YAML
input. `demo/example.json` is the same demonstration protocol in JSON form.

Run `python3 test_protocollint.py` for the focused check.
